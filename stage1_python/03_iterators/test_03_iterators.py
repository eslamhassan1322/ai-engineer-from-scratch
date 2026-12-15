"""اختبارات iterators.py: بروتوكول الـ iteration بالتفصيل."""

from __future__ import annotations

import pytest

from iterators import (
    CountDown,
    CountDownRange,
    LazyRange,
    chain_two,
    manual_for,
    read_until_sentinel,
)


def test_iterator_returns_itself_from_iter() -> None:
    counter = CountDown(3)
    assert iter(counter) is counter


def test_iterator_is_one_shot() -> None:
    counter = CountDown(3)
    assert list(counter) == [3, 2, 1]
    assert list(counter) == []


def test_iterator_raises_stop_iteration_at_the_end() -> None:
    counter = CountDown(1)
    assert next(counter) == 1
    with pytest.raises(StopIteration):
        next(counter)


def test_iterable_can_be_looped_more_than_once() -> None:
    counter = CountDownRange(3)
    assert iter(counter) is not counter
    assert list(counter) == [3, 2, 1]
    assert list(counter) == [3, 2, 1]


def test_manual_for_matches_the_real_for_loop() -> None:
    assert manual_for([1, 2, 3]) == [1, 2, 3]
    assert manual_for("abc") == ["a", "b", "c"]
    assert manual_for(CountDownRange(2)) == [2, 1]
    assert manual_for(x * 2 for x in range(3)) == [0, 2, 4]


def test_chain_two_keeps_order_and_stops() -> None:
    assert list(chain_two([1, 2], ["a"])) == [1, 2, "a"]
    assert list(chain_two([], [1])) == [1]


def test_read_until_sentinel_stops_at_sentinel() -> None:
    values = iter(["line 1", "line 2", "", "never read"])
    assert list(read_until_sentinel(lambda: next(values), "")) == ["line 1", "line 2"]


def test_builtin_iter_with_sentinel_behaves_the_same() -> None:
    values = iter([1, 2, 3, -1, 99])
    assert list(iter(lambda: next(values), -1)) == [1, 2, 3]


def test_lazy_range_basics() -> None:
    r = LazyRange(4)
    assert list(r) == [0, 1, 2, 3]
    assert list(r) == [0, 1, 2, 3]   # re-iterable
    assert len(r) == 4
    assert r[2] == 2
    assert r[-1] == 3


def test_lazy_range_index_error() -> None:
    r = LazyRange(2)
    with pytest.raises(IndexError):
        _ = r[5]


def test_for_works_on_any_iterable_we_write() -> None:
    collected = []
    for value in CountDownRange(3):
        collected.append(value)
    assert collected == [3, 2, 1]
