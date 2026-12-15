"""اختبارات perf.py: تعقيد مثبت بعدّ العمليات، ومقارنات مش flaky."""

from __future__ import annotations

import pytest

from perf import (
    WithDict,
    WithSlots,
    bench,
    concat_with_join,
    concat_with_plus,
    count_membership_list,
    count_membership_set,
    count_ops_linear,
    count_ops_quadratic,
    instance_size,
    profile_me,
    top_functions,
)


def test_quadratic_grows_by_four_when_n_doubles() -> None:
    assert count_ops_quadratic(100) == 10_000
    assert count_ops_quadratic(200) == 40_000
    ratio = count_ops_quadratic(200) / count_ops_quadratic(100)
    assert ratio == pytest.approx(4.0)


def test_linear_grows_by_two_when_n_doubles() -> None:
    assert count_ops_linear(100) == 100
    ratio = count_ops_linear(200) / count_ops_linear(100)
    assert ratio == pytest.approx(2.0)


def test_list_membership_is_quadratic() -> None:
    # n بحث، كل بحث بيمشي على n عنصر في المتوسط: ~n^2/2 مقارنة
    assert count_membership_list(100) == 5050
    ratio = count_membership_list(200) / count_membership_list(100)
    assert 3.5 < ratio < 4.5


def test_set_membership_is_linear() -> None:
    assert count_membership_set(100) == 100
    ratio = count_membership_set(200) / count_membership_set(100)
    assert ratio == pytest.approx(2.0)


def test_bench_returns_a_non_negative_float() -> None:
    elapsed = bench(sum, range(1000), repeat=2)
    assert isinstance(elapsed, float)
    assert elapsed >= 0.0


def test_join_and_plus_produce_the_same_string() -> None:
    parts = [str(i) for i in range(500)]
    assert concat_with_join(parts) == concat_with_plus(parts)


def test_join_is_faster_than_repeated_concatenation() -> None:
    parts = [str(i) for i in range(5000)]
    join_time = bench(concat_with_join, parts, repeat=2)
    plus_time = bench(concat_with_plus, parts, repeat=2)
    assert join_time < plus_time


def test_slots_remove_the_instance_dict() -> None:
    plain = WithDict(1, 2)
    slotted = WithSlots(1, 2)

    assert hasattr(plain, "__dict__")
    assert not hasattr(slotted, "__dict__")

    with pytest.raises(AttributeError):
        slotted.extra = 3   # type: ignore[attr-defined]


def test_slots_instance_is_smaller() -> None:
    assert instance_size(WithSlots(1, 2)) < instance_size(WithDict(1, 2))


def test_profile_me_returns_result_and_report() -> None:
    total, report = profile_me(100)
    assert total == sum(i * i for i in range(100))
    assert "function calls" in report or "ncalls" in report


def test_top_functions_is_sorted_by_cumulative_time() -> None:
    rows = top_functions(500)
    assert rows, "لازم يكون فيه صف واحد على الأقل"
    for name, ncalls, cumtime in rows:
        assert isinstance(name, str) and name
        assert ncalls >= 1
        assert cumtime >= 0.0
    times = [row[2] for row in rows]
    assert times == sorted(times, reverse=True)
