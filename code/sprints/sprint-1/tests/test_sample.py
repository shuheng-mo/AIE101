from collections import Counter

import pytest

from sprint1.sample import allocate, stratified_ids


def _rows():
    # 形状仿 Verified：一个大 repo 占多数，难度分布不均
    rows = []
    for i in range(60):
        rows.append({"instance_id": f"django__django-{i}", "repo": "django/django",
                     "difficulty": "<15 min fix" if i < 30 else "15 min - 1 hour"})
    for i in range(20):
        rows.append({"instance_id": f"sympy__sympy-{i}", "repo": "sympy/sympy",
                     "difficulty": "15 min - 1 hour" if i < 15 else "1-4 hours"})
    return rows


def test_allocate_sums_and_covers_every_stratum():
    alloc = allocate({"a": 70, "b": 25, "c": 5}, 10)
    assert sum(alloc.values()) == 10
    assert all(v >= 1 for v in alloc.values())
    assert alloc["a"] > alloc["b"] > 0


def test_allocate_rejects_oversize():
    with pytest.raises(ValueError):
        allocate({"a": 3}, 4)


def test_stratified_ids_deterministic_and_unique():
    a = stratified_ids(_rows(), 12, seed=0)
    assert a == stratified_ids(_rows(), 12, seed=0)
    assert len(a) == len(set(a)) == 12


def test_stratified_ids_not_dominated_by_one_repo():
    picked = stratified_ids(_rows(), 12, seed=1)
    repos = Counter(i.split("__")[0] for i in picked)
    assert repos["sympy"] >= 3  # 按 repo 轮转，小 repo 不会被大 repo 挤掉
