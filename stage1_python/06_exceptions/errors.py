"""Exceptions: hierarchy، chaining، retry، وترتيب try/except/else/finally."""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable, TypeVar

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1) hierarchy
# ---------------------------------------------------------------------------

class AppError(Exception):
    """كل أخطاء التطبيق بترث من هنا، عشان الكود اللي برّه يقدر يمسكها كلها."""

    def __init__(self, message: str, *, code: str = "app_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class ValidationError(AppError):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"{field}: {message}", code="validation_error")
        self.field = field


class NotFoundError(AppError):
    def __init__(self, what: str, identifier: Any) -> None:
        super().__init__(f"{what} {identifier!r} not found", code="not_found")
        self.what = what
        self.identifier = identifier


class ConfigError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="config_error")


# ---------------------------------------------------------------------------
# 2) التحقق
# ---------------------------------------------------------------------------

def validate_age(age: Any) -> int:
    """بترمي ValidationError بمعلومة كاملة، مش رسالة فاضية."""
    if not isinstance(age, int) or isinstance(age, bool):
        raise ValidationError("age", f"must be an int, got {type(age).__name__}")
    if age < 0:
        raise ValidationError("age", f"must be >= 0, got {age}")
    if age > 130:
        raise ValidationError("age", f"must be <= 130, got {age}")
    return age


def get_user(users: dict[str, dict[str, Any]], user_id: str) -> dict[str, Any]:
    try:
        return users[user_id]
    except KeyError as exc:
        raise NotFoundError("user", user_id) from exc


def load_port(raw: str) -> int:
    """بتحوّل خطأ int() لخطأ بتاعنا، مع الحفاظ على السبب في __cause__."""
    try:
        port = int(raw)
    except ValueError as exc:
        raise ConfigError(f"port must be an integer, got {raw!r}") from exc
    if not 1 <= port <= 65535:
        raise ConfigError(f"port out of range: {port}")
    return port


# ---------------------------------------------------------------------------
# 3) retry
# ---------------------------------------------------------------------------

def retry_on(exc_types: tuple[type[BaseException], ...], times: int = 3) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """بيعيد المحاولة على الأنواع المحددة بس. أي استثناء تاني بيطلع فوراً."""

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_error: BaseException | None = None
            for attempt in range(1, times + 1):
                try:
                    result = fn(*args, **kwargs)
                except exc_types as exc:
                    last_error = exc
                    wrapper.attempts = attempt  # type: ignore[attr-defined]
                else:
                    wrapper.attempts = attempt  # type: ignore[attr-defined]
                    return result
            assert last_error is not None
            raise last_error

        wrapper.attempts = 0  # type: ignore[attr-defined]
        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# 4) suppress + ترتيب التنفيذ
# ---------------------------------------------------------------------------

class my_suppress:
    """نسخة من contextlib.suppress."""

    def __init__(self, *exceptions: type[BaseException]) -> None:
        self.exceptions = exceptions

    def __enter__(self) -> None:
        return None

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if exc_type is None:
            return False
        return issubclass(exc_type, self.exceptions)


def ordered_steps(log: list[str], fail: bool = False) -> str:
    """بتثبت الترتيب: try -> except/else -> finally."""
    try:
        log.append("try")
        if fail:
            raise ValueError("step failed")
        result = "ok"
    except ValueError:
        log.append("except")
        result = "handled"
    else:
        log.append("else")
    finally:
        log.append("finally")
    return result


def safe_divide(a: float, b: float) -> tuple[bool, float | None, str | None]:
    """النمط التاني: error كقيمة بدل استثناء، لما الفشل متوقع وروتيني."""
    if b == 0:
        return False, None, "division by zero"
    return True, a / b, None


if __name__ == "__main__":
    for raw in ["8080", "abc", "99999"]:
        try:
            print("port:", load_port(raw))
        except ConfigError as exc:
            print("ConfigError:", exc, "| cause:", type(exc.__cause__).__name__)

    log: list[str] = []
    print("success:", ordered_steps(log), log)
    log.clear()
    print("failure:", ordered_steps(log, fail=True), log)
    print("safe_divide:", safe_divide(1, 0))
