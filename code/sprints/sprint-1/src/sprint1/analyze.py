"""Turn results/ and runs/ into the numbers and figures the article uses.

    summary    results/*.resolved.json → results/summary.csv
               one row per (model, harness): n, attempts, resolve rate + Wilson CI,
               pass@k and pass^k over attempts, cost per instance
    tokens     runs/**/*.traj.json → results/context-tokens.csv
               prompt_tokens per turn per instance — the 「越聊越长」 curve
    compare    paired bootstrap of resolve-rate difference, baseline vs a harness variant

Cost is computed here, not by litellm: tokens from each response's `usage`
× configs/prices.yaml (新型号大多不在 litellm 价格表里).

Figures follow the Q3 notebook's rule: the title states the conclusion, not "图 3".

Usage:
    python -m sprint1.analyze summary
    python -m sprint1.analyze tokens
    python -m sprint1.analyze compare --model deepseek --variant truncate-2k
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
RESULTS = HERE / "results"
RUNS = HERE / "runs"


def load_resolved() -> dict[tuple[str, str, int], dict[str, bool]]:
    """{(model, harness, attempt): {instance_id: resolved}} from results/."""
    out = {}
    for path in sorted(RESULTS.glob("*.resolved.json")):
        model, harness, attempt = path.name.removesuffix(".resolved.json").split("__")
        out[(model, harness, int(attempt.removeprefix("attempt-")))] = json.loads(path.read_text())
    return out


def iter_turn_usage(traj_path: Path) -> Iterator[dict]:
    """Yield the `usage` block of every model response in one trajectory, in order."""
    data = json.loads(traj_path.read_text())
    for msg in data.get("messages", []):
        usage = (msg.get("extra") or {}).get("response", {}).get("usage")
        if msg.get("role") == "assistant" and usage:
            yield usage


def cmd_summary(_: argparse.Namespace) -> None:
    # TODO(sprint1): 按 (model, harness) 聚合 → wilson_ci / pass_at_k / pass_hat_k（stats.py），
    # 成本 = Σ usage × prices.yaml，写 results/summary.csv
    raise NotImplementedError


def cmd_tokens(_: argparse.Namespace) -> None:
    # TODO(sprint1): 遍历 RUNS/**/*.traj.json，用 iter_turn_usage 写长表
    # (model, harness, attempt, instance_id, turn, prompt_tokens, completion_tokens, cached_tokens)
    raise NotImplementedError


def cmd_compare(args: argparse.Namespace) -> None:
    # TODO(sprint1): 同一 model、同一 attempt 的 baseline vs variant → stats.paired_bootstrap_diff
    raise NotImplementedError


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("summary").set_defaults(func=cmd_summary)
    sub.add_parser("tokens").set_defaults(func=cmd_tokens)
    p = sub.add_parser("compare")
    p.add_argument("--model", required=True)
    p.add_argument("--variant", required=True)
    p.add_argument("--baseline", default="baseline")
    p.set_defaults(func=cmd_compare)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
