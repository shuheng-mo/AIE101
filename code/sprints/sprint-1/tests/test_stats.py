import math

import pytest

from sprint1.stats import (
    paired_bootstrap_diff,
    pass_at_k,
    pass_hat_k,
    per_instance_counts,
    wilson_ci,
)


def test_wilson_known_value():
    # 13/14 —— Elytra README 里那个 92.9%。R: prop.test(13, 14, correct=FALSE)$conf.int
    lo, hi = wilson_ci(13, 14)
    assert lo == pytest.approx(0.6853, abs=1e-4)
    assert hi == pytest.approx(0.9873, abs=1e-4)


def test_wilson_edges_stay_in_unit_interval():
    assert wilson_ci(0, 10)[0] == 0.0
    assert wilson_ci(10, 10)[1] == 1.0
    assert wilson_ci(0, 10)[1] > 0  # 0/10 不等于「肯定为 0」


def test_wilson_rejects_bad_input():
    with pytest.raises(ValueError):
        wilson_ci(1, 0)
    with pytest.raises(ValueError):
        wilson_ci(5, 4)


def test_pass_at_k():
    assert pass_at_k(5, 0, 1) == 0.0
    assert pass_at_k(5, 5, 3) == 1.0
    assert pass_at_k(5, 2, 1) == pytest.approx(0.4)
    # 1 - C(3,2)/C(5,2) = 1 - 3/10
    assert pass_at_k(5, 2, 2) == pytest.approx(0.7)
    assert pass_at_k(5, 3, 3) == 1.0  # n-c < k


def test_pass_hat_k():
    assert pass_hat_k(5, 5, 5) == 1.0
    assert pass_hat_k(5, 2, 3) == 0.0
    # C(3,2)/C(5,2) = 3/10
    assert pass_hat_k(5, 3, 2) == pytest.approx(0.3)
    # k=1 时 pass@1 与 pass^1 相等
    assert pass_hat_k(5, 3, 1) == pytest.approx(pass_at_k(5, 3, 1))


def test_pass_k_rejects_bad_input():
    with pytest.raises(ValueError):
        pass_at_k(5, 6, 1)
    with pytest.raises(ValueError):
        pass_hat_k(5, 2, 0)


def test_paired_bootstrap_diff():
    a = {f"i{j}": j < 5 for j in range(10)}
    b = {f"i{j}": j < 8 for j in range(10)}
    point, lo, hi = paired_bootstrap_diff(a, b, n_boot=2000)
    assert point == pytest.approx(0.3)
    assert lo <= point <= hi
    assert lo >= 0  # b 在每道题上都不比 a 差


def test_paired_bootstrap_diff_identical_runs():
    a = {"x": True, "y": False}
    assert paired_bootstrap_diff(a, a, n_boot=100) == (0.0, 0.0, 0.0)


def test_paired_bootstrap_requires_overlap():
    with pytest.raises(ValueError):
        paired_bootstrap_diff({"a": True}, {"b": True})


def test_per_instance_counts():
    runs = [{"x": True, "y": False}, {"x": True, "y": True}, {"x": False}]
    assert per_instance_counts(runs) == {"x": (3, 2), "y": (2, 1)}
    assert math.isclose(pass_at_k(*per_instance_counts(runs)["x"], 1), 2 / 3)
