"""One entry point for every Sprint 1 run: model × harness × attempt.

Wraps `mini-extra swebench` (minisweagent.run.benchmarks.swebench) instead of
re-implementing it, adding three things it doesn't do:

  1. config stacking: builtin swebench.yaml ← configs/models/<m>.yaml ← configs/harness/<h>.yaml,
     merged once and saved as runs/.../config.yaml (the exact config the run used);
  2. agent-class injection for harness variants that need code (sprint1.agent_class);
  3. a manifest.json per run (unified eval protocol, see manifest.py).

Usage:
    python -m sprint1.run --model deepseek --harness baseline --subset data/smoke-5.txt --dry-run
    python -m sprint1.run --model deepseek --harness truncate-2k --subset data/subset-30-seed0.txt --attempt 1

Output: runs/<model>/<harness>/attempt-<k>/{config.yaml, manifest.json, preds.json, <id>/<id>.traj.json}
Then: python -m sprint1.evaluate runs/<model>/<harness>/attempt-<k>
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import sys
from pathlib import Path

import yaml

from sprint1.manifest import build_manifest, write_manifest

HERE = Path(__file__).resolve().parents[2]  # code/sprints/sprint-1
REPO_ROOT = HERE.parents[2]
CONFIGS = HERE / "configs"
DATASET = "princeton-nlp/SWE-Bench_Verified"
SPLIT = "test"


def merged_config(model_key: str, harness: str) -> tuple[dict, dict]:
    """Return (config for mini-swe-agent, sprint1-only settings)."""
    from minisweagent.config import get_config_from_spec
    from minisweagent.utils.serialize import recursive_merge

    specs = [
        "swebench.yaml",  # builtin, resolved by mini-swe-agent
        CONFIGS / "models" / f"{model_key}.yaml",
        CONFIGS / "harness" / f"{harness}.yaml",
    ]
    config = recursive_merge(*[get_config_from_spec(s) or {} for s in specs])
    extra = config.pop("sprint1", {}) or {}
    return config, extra


def unfinished_fields(config: dict) -> list[str]:
    """Placeholders that must be filled before spending money."""
    model = config.get("model", {})
    problems = []
    if "TODO" in str(model.get("model_name", "")):
        problems.append("model.model_name")
    if model.get("model_kwargs", {}).get("temperature") is None:
        problems.append("model.model_kwargs.temperature")
    return problems


def filter_regex(subset: Path) -> str:
    ids = [line.strip() for line in subset.read_text().splitlines() if line.strip()]
    if not ids:
        raise SystemExit(f"{subset} is empty")
    return "^(" + "|".join(re.escape(i) for i in ids) + ")$"


def load_class(dotted: str) -> type:
    module, name = dotted.rsplit(".", 1)
    return getattr(importlib.import_module(module), name)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="configs/models/<name>.yaml")
    ap.add_argument("--harness", default="baseline", help="configs/harness/<name>.yaml")
    ap.add_argument("--subset", type=Path, required=True, help="file of instance ids (sprint1.sample)")
    ap.add_argument("--attempt", type=int, default=1, help="repeat index, for pass@k / pass^k")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--redo-existing", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print merged config + manifest, run nothing")
    args = ap.parse_args()

    config, extra = merged_config(args.model, args.harness)
    out_dir = HERE / "runs" / args.model / args.harness / f"attempt-{args.attempt}"
    manifest = build_manifest(
        repo_root=REPO_ROOT,
        model_key=args.model,
        model_name=config.get("model", {}).get("model_name", ""),
        harness=args.harness,
        attempt=args.attempt,
        dataset=DATASET,
        split=SPLIT,
        subset_path=args.subset,
        merged_config=config,
        resolve_revision=not args.dry_run,
    )

    if args.dry_run:
        print(yaml.safe_dump(config, allow_unicode=True, sort_keys=False))
        print("# sprint1:", json.dumps(extra, ensure_ascii=False))
        print("# manifest:", json.dumps(manifest, indent=2, ensure_ascii=False))
        print("# output dir:", out_dir.relative_to(HERE))
        if todo := unfinished_fields(config):
            print("# still TODO before a real run:", ", ".join(todo))
        return

    if todo := unfinished_fields(config):
        raise SystemExit(f"fill these in configs/ first: {', '.join(todo)}")
    if manifest["git"]["dirty"]:
        print("warning: git tree is dirty — this run is not reproducible from a commit", file=sys.stderr)

    out_dir.mkdir(parents=True, exist_ok=True)
    config_path = out_dir / "config.yaml"
    config_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False))
    write_manifest(manifest, out_dir)

    from minisweagent.run.benchmarks import swebench

    if agent_class := extra.get("agent_class"):
        swebench.ProgressTrackingAgent = load_class(agent_class)

    swebench.app(
        [
            "--subset", "verified",
            "--split", SPLIT,
            "--filter", filter_regex(args.subset),
            "-o", str(out_dir),
            "-w", str(args.workers),
            "-c", str(config_path),
            *(["--redo-existing"] if args.redo_existing else []),
        ],
        standalone_mode=False,
    )


if __name__ == "__main__":
    main()
