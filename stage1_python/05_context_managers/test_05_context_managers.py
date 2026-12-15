"""اختبارات context_managers.py: الترتيب، الـ suppression، والـ rollback."""

from __future__ import annotations

import pytest

from context_managers import (
    Timer,
    Transaction,
    managed_resource,
    my_contextmanager,
    suppress_errors,
)


def test_exit_runs_on_normal_exit_and_returns_value() -> None:
    log: list[str] = []
    with managed_resource(log, "db") as name:
        assert name == "db"
        log.append("inside")
    assert log == ["open db", "inside", "close db"]


def test_exit_runs_on_exception_and_exception_propagates() -> None:
    log: list[str] = []
    with pytest.raises(ValueError, match="bad"):
        with managed_resource(log, "db"):
            raise ValueError("bad")
    assert log == ["open db", "close db"]


def test_nesting_order() -> None:
    log: list[str] = []
    with managed_resource(log, "a"):
        with managed_resource(log, "b"):
            log.append("body")
    assert log == ["open a", "open b", "body", "close b", "close a"]


def test_transaction_rolls_back_on_exception() -> None:
    store = {"balance": 100, "owner": "eslam"}
    transaction = Transaction(store)

    with pytest.raises(RuntimeError):
        with transaction as data:
            data["balance"] = 0
            raise RuntimeError("payment failed")

    assert store == {"balance": 100, "owner": "eslam"}
    assert transaction.rolled_back is True


def test_transaction_commits_on_success() -> None:
    store = {"balance": 100}
    with Transaction(store) as data:
        data["balance"] = 50
    assert store == {"balance": 50}


def test_suppress_errors_only_swallows_listed_types() -> None:
    with suppress_errors(ValueError):
        raise ValueError("swallowed")

    with pytest.raises(KeyError):
        with suppress_errors(ValueError):
            raise KeyError("not listed")


def test_timer_measures_even_when_body_raises() -> None:
    timer = Timer()
    with pytest.raises(RuntimeError):
        with timer:
            raise RuntimeError("boom")
    assert timer.elapsed >= 0.0


def test_my_contextmanager_yields_the_value() -> None:
    @my_contextmanager
    def open_thing(name: str):
        yield f"thing:{name}"

    with open_thing("x") as value:
        assert value == "thing:x"


def test_my_contextmanager_runs_cleanup_on_exception() -> None:
    log: list[str] = []

    @my_contextmanager
    def guard():
        log.append("enter")
        try:
            yield "ok"
        finally:
            log.append("exit")

    with pytest.raises(ValueError):
        with guard() as value:
            assert value == "ok"
            raise ValueError("boom")

    assert log == ["enter", "exit"]


def test_my_contextmanager_can_suppress_by_swallowing() -> None:
    @my_contextmanager
    def ignore_value_error():
        try:
            yield
        except ValueError:
            pass   # بنبلع الاستثناء: الـ generator بيخلص عادي

    with ignore_value_error():
        raise ValueError("suppressed")


def test_my_contextmanager_receives_the_exception_inside_the_generator() -> None:
    seen: list[str] = []

    @my_contextmanager
    def watcher():
        try:
            yield
        except KeyError as exc:
            seen.append(str(exc))
            raise

    with pytest.raises(KeyError):
        with watcher():
            raise KeyError("missing-key")

    assert seen == ["'missing-key'"]
