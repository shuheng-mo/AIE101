"""Stratified subset of SWE-bench Verified.

Verified ships a human `difficulty` label per instance ("<15 min fix",
"15 min - 1 hour", "1-4 hours", ">4 hours"). A plain slice `0:30` would be
almost all django (instances are sorted by repo), so we stratify by difficulty
and, inside each stratum, round-robin across repos. Fixed seed → the same file
every time; the file goes into git so the subset is part of the record.

Usage:
    python -m sprint1.sample --n 30 --seed 0
    python -m sprint1.sample --n 5 --seed 0 --out data/smoke-5.txt   # 先测 5 题的成本和耗时

Output: one instance_id per line. `sprint1.run` turns it into the --filter regex.
"""

from __future__ import annotations

import argparse
import random
from collections import defaultdict
from pathlib import Path

DATASET = "princeton-nlp/SWE-Bench_Verified"
SPLIT = "test"
HERE = Path(__file__).resolve().parents[2]


def allocate(sizes: dict[str, int], n: int) -> dict[str, int]:
    """Proportional allocation with largest-remainder rounding; every non-empty
    stratum gets at least one slot when n allows it."""
    total = sum(sizes.values())
    if n > total:
        raise ValueError(f"asked for {n}, only {total} instances")
    raw = {k: n * v / total for k, v in sizes.items()}
    alloc = {k: int(x) for k, x in raw.items()}
    if n >= len(sizes):
        for k in alloc:
            alloc[k] = max(alloc[k], 1)
    while sum(alloc.values()) < n:
        k = max(raw, key=lambda s: (raw[s] - alloc[s], sizes[s]))
        alloc[k] += 1
        raw[k] = alloc[k]  # don't pick the same remainder twice
    while sum(alloc.values()) > n:
        k = max(alloc, key=lambda s: alloc[s])
        alloc[k] -= 1
    return alloc


def stratified_ids(rows: list[dict], n: int, seed: int) -> list[str]:
    rng = random.Random(seed)
    by_diff: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_diff[r["difficulty"]][r["repo"]].append(r["instance_id"])
    sizes = {d: sum(len(v) for v in repos.values()) for d, repos in by_diff.items()}
    picked: list[str] = []
    for diff, k in sorted(allocate(sizes, n).items()):
        repos = by_diff[diff]
        pools = {repo: rng.sample(ids, len(ids)) for repo, ids in sorted(repos.items())}
        order = rng.sample(sorted(pools), len(pools))
        while k > 0:  # round-robin across repos so no single repo dominates a stratum
            for repo in order:
                if k and pools[repo]:
                    picked.append(pools[repo].pop())
                    k -= 1
    return sorted(picked)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, required=True, help="subset size")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, help="default: data/subset-<n>-seed<seed>.txt")
    args = ap.parse_args()

    from datasets import load_dataset  # heavy import, only when actually sampling

    rows = list(load_dataset(DATASET, split=SPLIT))
    ids = stratified_ids(rows, args.n, args.seed)
    out = args.out or HERE / "data" / f"subset-{args.n}-seed{args.seed}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(ids) + "\n")
    print(f"wrote {len(ids)} ids → {out}")


if __name__ == "__main__":
    main()
