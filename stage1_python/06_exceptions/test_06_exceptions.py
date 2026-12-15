"""اختبارات errors.py: الأنواع، السلسلة، الـ retry، والترتيب."""

from __future__ import annotations

import pytest

from errors import (
    AppError,
    ConfigError,
    NotFoundError,
    ValidationError,
    get_user,
    load_port,
    my_suppress,
    ordered_steps,
    retry_on,
    safe_divide,
    validate_age,
)


def test_hierarchy_is_caught_by_the_base_class() -> None:
    with pytest.raises(AppError):
        validate_age(-1)
    with pytest.raises(AppError):
        load_port("abc")
    with pytest.raises(AppError):
        get_user({}, "u1")


def test_validation_error_carries_field_and_message() -> None:
    with pytest.raises(ValidationError) as info:
        validate_age(-5)
    assert info.value.field == "age"
    assert "must be >= 0, got -5" in str(info.value)
    assert info.value.code == "validation_error"


def test_validation_rejects_wrong_type() -> None:
    with pytest.raises(ValidationError, match="must be an int, got str"):
        validate_age("20")
    # bool هو subclass من int، فلازم نرفضه بالذات
    with pytest.raises(ValidationError):
        validate_age(True)


def test_not_found_error_chains_the_key_error() -> None:
    with pytest.raises(NotFoundError) as info:
        get_user({"u2": {}}, "u1")
    assert isinstance(info.value.__cause__, KeyError)
    assert info.value.identifier == "u1"


def test_config_error_keeps_the_original_cause() -> None:
    with pytest.raises(ConfigError) as info:
        load_port("abc")
    assert isinstance(info.value.__cause__, ValueError)
    assert "got 'abc'" in str(info.value)


def test_load_port_accepts_valid_and_rejects_out_of_range() -> None:
    assert load_port("8080") == 8080
    with pytest.raises(ConfigError, match="out of range"):
        load_port("99999")


def test_retry_only_retries_listed_exceptions() -> None:
    calls = {"n": 0}

    @retry_on((ValueError,), times=3)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("again")
        return "done"

    assert flaky() == "done"
    assert calls["n"] == 3
    assert flaky.attempts == 3  # type: ignore[attr-defined]


def test_retry_does_not_swallow_unlisted_exceptions() -> None:
    calls = {"n": 0}

    @retry_on((ValueError,), times=3)
    def wrong_error() -> None:
        calls["n"] += 1
        raise TypeError("not retried")

    with pytest.raises(TypeError):
        wrong_error()
    assert calls["n"] == 1


def test_retry_reraises_last_error_after_giving_up() -> None:
    @retry_on((ValueError,), times=2)
    def always_fails() -> None:
        raise ValueError("still bad")

    with pytest.raises(ValueError, match="still bad"):
        always_fails()


def test_suppress_swallows_only_listed_types() -> None:
    with my_suppress(ValueError, KeyError):
        raise KeyError("k")

    with pytest.raises(TypeError):
        with my_suppress(ValueError):
            raise TypeError("t")


def test_execution_order_success() -> None:
    log: list[str] = []
    assert ordered_steps(log) == "ok"
    assert log == ["try", "else", "finally"]


def test_execution_order_failure() -> None:
    log: list[str] = []
    assert ordered_steps(log, fail=True) == "handled"
    assert log == ["try", "except", "finally"]


def test_safe_divide_returns_errors_as_values() -> None:
    assert safe_divide(10, 4) == (True, 2.5, None)
    assert safe_divide(1, 0) == (False, None, "division by zero")
