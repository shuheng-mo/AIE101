"""Statistics for Sprint 1 — every success rate leaves here with an interval.

Unified eval protocol (from Sprint 1 on): a resolve rate is never reported as a
bare percentage. These four functions are the whole toolkit:

    wilson_ci(successes, n)        95% Wilson score interval for one rate
    pass_at_k(n, c, k)             unbiased pass@k — at least one of k tries passes
    pass_hat_k(n, c, k)            pass^k (τ-bench) — all k tries pass
    paired_bootstrap_diff(a, b)    CI for rate(b) - rate(a) on the same instances

pass@k 衡量「多试几次能不能撞对」，pass^k 衡量「每次都对」——上线要看的是后者。

Stdlib only, so the numbers can be checked without the agent stack installed.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence

Z_95 = 1.959963984540054


def wilson_ci(successes: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """Wilson score interval. Unlike the normal approximation it stays inside
    [0, 1] and behaves at 0/n and n/n — which is exactly where small eval sets live."""
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= successes <= n:
        raise ValueError("successes must be in [0, n]")
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    # 0/n 的下界、n/n 的上界在数学上恰好是 0 和 1；钉住，免得浮点误差变成 0.9999…
    lo = 0.0 if successes == 0 else max(0.0, centre - half)
    hi = 1.0 if successes == n else min(1.0, centre + half)
    return lo, hi


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k from n samples with c correct (Chen et al., 2021):
    1 - C(n-c, k) / C(n, k)."""
    _check_nck(n, c, k)
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """pass^k from τ-bench: probability that k draws (without replacement)
    from the n samples are *all* correct, C(c, k) / C(n, k)."""
    _check_nck(n, c, k)
    return math.comb(c, k) / math.comb(n, k)


def paired_bootstrap_diff(
    a: Mapping[str, bool],
    b: Mapping[str, bool],
    *,
    n_boot: int = 10_000,
    seed: int = 0,
    alpha: float = 0.05,
) -> tuple[float, float, float]:
    """Point estimate and percentile CI of rate(b) - rate(a), resampling
    *instances* (paired), so per-instance difficulty cancels out.

    Only instances present in both runs are used."""
    ids = sorted(a.keys() & b.keys())
    if not ids:
        raise ValueError("no shared instances between the two runs")
    diffs = [int(b[i]) - int(a[i]) for i in ids]
    point = sum(diffs) / len(diffs)
    rng = random.Random(seed)
    boots = sorted(
        sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n_boot)
    )
    lo = boots[int(alpha / 2 * n_boot)]
    hi = boots[min(n_boot - 1, int((1 - alpha / 2) * n_boot))]
    return point, lo, hi


def per_instance_counts(attempts: Sequence[Mapping[str, bool]]) -> dict[str, tuple[int, int]]:
    """Fold several attempts of the same run into {instance_id: (n, c)} for pass@k / pass^k."""
    counts: dict[str, tuple[int, int]] = {}
    for attempt in attempts:
        for iid, ok in attempt.items():
            n, c = counts.get(iid, (0, 0))
            counts[iid] = (n + 1, c + int(ok))
    return counts


def _check_nck(n: int, c: int, k: int) -> None:
    if not 0 <= c <= n:
        raise ValueError("c must be in [0, n]")
    if not 1 <= k <= n:
        raise ValueError("k must be in [1, n]")
