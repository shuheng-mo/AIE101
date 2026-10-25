"""Grade a run's preds.json, two ways, one output format.

    sbcli  (default)  SWE-bench's free cloud grader via `sb-cli`. Needs SWEBENCH_API_KEY.
    local             swebench.harness.run_evaluation in local Docker. Offline and
                      self-reproducible, but on Apple Silicon the x86 images run under
                      emulation: slow, tens of GB of images. Needs `uv sync --extra local-eval`.

Both end in the same file, so analyze.py never cares which grader ran:

    results/<model>__<harness>__attempt-<k>.resolved.json   {instance_id: true|false}

Instances the agent never submitted (empty patch) count as false, not as missing —
a crash is a failure of the harness, and the article reports it as one.

Usage:
    python -m sprint1.evaluate runs/deepseek/baseline/attempt-1
    python -m sprint1.evaluate runs/deepseek/baseline/attempt-1 --grader local --workers 4
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
RESULTS = HERE / "results"


def run_id(run_dir: Path) -> str:
    """runs/deepseek/baseline/attempt-1 → deepseek__baseline__attempt-1"""
    rel = run_dir.resolve().relative_to((HERE / "runs").resolve())
    return "__".join(rel.parts)


def grade_sbcli(preds: Path, rid: str) -> dict[str, bool]:
    subprocess.run(
        ["sb-cli", "submit", "swe-bench_verified", "test",
         "--predictions_path", str(preds), "--run_id", rid],
        check=True,
    )
    # TODO(sprint1): `sb-cli get-report swe-bench_verified test <rid> -o <dir>` 拿报告，
    # 第一次跑时看清报告的 JSON 结构，再把 resolved_ids 解析进来。
    raise NotImplementedError("parse sb-cli report into {instance_id: resolved}")


def grade_local(preds: Path, rid: str, workers: int) -> dict[str, bool]:
    subprocess.run(
        ["python", "-m", "swebench.harness.run_evaluation",
         "--dataset_name", "princeton-nlp/SWE-bench_Verified",
         "--predictions_path", str(preds), "--run_id", rid,
         "--max_workers", str(workers)],
        check=True,
    )
    # TODO(sprint1): 解析 harness 写出的 <model>.<rid>.json 汇总报告的 resolved_ids。
    raise NotImplementedError("parse local harness report into {instance_id: resolved}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--grader", choices=["sbcli", "local"], default="sbcli")
    ap.add_argument("--workers", type=int, default=4, help="local grader only")
    args = ap.parse_args()

    preds = args.run_dir / "preds.json"
    if not preds.exists():
        raise SystemExit(f"no preds.json in {args.run_dir}")
    rid = run_id(args.run_dir)
    submitted = json.loads(preds.read_text())

    resolved = grade_sbcli(preds, rid) if args.grader == "sbcli" else grade_local(preds, rid, args.workers)
    resolved = {iid: bool(resolved.get(iid, False)) for iid in submitted}

    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{rid}.resolved.json"
    out.write_text(json.dumps(resolved, indent=2, sort_keys=True) + "\n")
    print(f"{sum(resolved.values())}/{len(resolved)} resolved → {out.relative_to(HERE)}")


if __name__ == "__main__":
    main()
