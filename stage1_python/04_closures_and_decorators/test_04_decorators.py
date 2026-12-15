"""اختبارات decorators.py: closures، late binding، decorators، والـ caches."""

from __future__ import annotations

import pytest

from decorators import (
    CallLogger,
    closure_cells,
    count_calls,
    late_binding_bug,
    late_binding_fixed,
    make_counter,
    my_lru_cache,
    my_lru_cache_true,
    retry,
    timer,
)


def test_closure_keeps_state_between_calls() -> None:
    counter = make_counter()
    assert counter() == 1
    assert counter() == 2
    assert counter() == 3


def test_each_closure_has_its_own_cell() -> None:
    first, second = make_counter(), make_counter()
    first()
    first()
    assert first() == 3
    assert second() == 1


def test_closure_cell_holds_the_current_value() -> None:
    counter = make_counter()
    counter()
    counter()
    assert closure_cells(counter) == [2]


def test_late_binding_bug_returns_last_value() -> None:
    assert [f() for f in late_binding_bug()] == [2, 2, 2]


def test_late_binding_fixed_captures_each_value() -> None:
    assert [f() for f in late_binding_fixed()] == [0, 1, 2]


def test_wraps_preserves_metadata() -> None:
    @count_calls
    def add(a: int, b: int) -> int:
        """بيجمع رقمين."""
        return a + b

    assert add.__name__ == "add"
    assert add.__doc__ == "بيجمع رقمين."
    assert add.__wrapped__(1, 2) == 3   # type: ignore[attr-defined]


def test_count_calls_counts_every_call() -> None:
    @count_calls
    def ping() -> str:
        return "pong"

    assert ping.calls == 0          # type: ignore[attr-defined]
    ping(), ping()
    assert ping.calls == 2          # type: ignore[attr-defined]
    assert ping() == "pong"


def test_retry_succeeds_after_failures() -> None:
    attempts = {"n": 0}

    @retry(times=3)
    def flaky() -> str:
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ValueError("not yet")
        return "ok"

    assert flaky() == "ok"
    assert flaky.attempts == 3      # type: ignore[attr-defined]


def test_retry_raises_the_last_error_when_it_gives_up() -> None:
    @retry(times=2)
    def always_fails() -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        always_fails()


def test_timer_records_elapsed_time() -> None:
    @timer
    def work() -> int:
        return sum(range(1000))

    assert work() == 499500
    assert work.last_seconds >= 0.0  # type: ignore[attr-defined]


def test_fifo_cache_evicts_the_oldest_inserted() -> None:
    calls: list[int] = []

    @my_lru_cache(maxsize=2)
    def double(x: int) -> int:
        calls.append(x)
        return x * 2

    double(1), double(2), double(1)   # 1 hit
    double(3)                          # بيشيل 1 لأنها أقدم حاجة اتضافت
    assert calls == [1, 2, 3]
    double(1)                          # miss تاني
    assert calls == [1, 2, 3, 1]
    assert double.cache_info() == {"hits": 1, "misses": 4, "size": 2}  # type: ignore[attr-defined]


def test_true_lru_keeps_the_recently_used_entry() -> None:
    calls: list[int] = []

    @my_lru_cache_true(maxsize=2)
    def double(x: int) -> int:
        calls.append(x)
        return x * 2

    double(1), double(2), double(1)   # 1 اتعملت hit، فبقت الأحدث
    double(3)                          # بيشيل 2 مش 1
    assert calls == [1, 2, 3]
    double(1)                          # لسه موجودة، مفيش نداء جديد
    assert calls == [1, 2, 3]
    assert double.cache_info() == {"hits": 2, "misses": 3, "size": 2}  # type: ignore[attr-defined]


def test_class_based_decorator_logs_calls() -> None:
    @CallLogger
    def greet(name: str, punctuation: str = "!") -> str:
        return f"hello {name}{punctuation}"

    assert greet("eslam") == "hello eslam!"
    assert greet("mona", punctuation="?") == "hello mona?"
    assert greet.log == [(("eslam",), {}), (("mona",), {"punctuation": "?"})]
    assert greet.__name__ == "greet"
