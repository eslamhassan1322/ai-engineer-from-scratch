"""Context managers: with من الداخل، rollback، و contextmanager مكتوبة من الصفر."""

from __future__ import annotations

import time
from functools import wraps
from typing import Any, Callable, Iterator, TypeVar

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1) class-based
# ---------------------------------------------------------------------------

class Timer:
    """بيقيس الوقت. الـ __exit__ بتشتغل حتى لو الـ block وقع."""

    def __init__(self) -> None:
        self.elapsed = 0.0
        self._start = 0.0

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.elapsed = time.perf_counter() - self._start
        return False  # متبلعش أي استثناء


class Transaction:
    """تعديلات في store، ولو حصل استثناء بترجع للحالة القديمة.

    الـ __exit__ بترجع False، فالاستثناء بيكمل بعد ما الـ rollback خلص.
    """

    def __init__(self, store: dict[str, Any]) -> None:
        self.store = store
        self._backup: dict[str, Any] = {}
        self.rolled_back = False

    def __enter__(self) -> dict[str, Any]:
        self._backup = dict(self.store)
        return self.store

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if exc_type is not None:
            self.store.clear()
            self.store.update(self._backup)
            self.rolled_back = True
        return False


class suppress_errors:
    """بتبلع الأنواع اللي إنت محددها بس، وبتسيب الباقي يعدّي."""

    def __init__(self, *exceptions: type[BaseException]) -> None:
        self.exceptions = exceptions

    def __enter__(self) -> None:
        return None

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if exc_type is None:
            return False
        return issubclass(exc_type, self.exceptions)


def managed_resource(log: list[str], name: str) -> "Resource":
    """مصنع بسيط لـ CM بيسجل الدخول والخروج."""
    return Resource(log, name)


class Resource:
    def __init__(self, log: list[str], name: str) -> None:
        self.log = log
        self.name = name

    def __enter__(self) -> str:
        self.log.append(f"open {self.name}")
        return self.name

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.log.append(f"close {self.name}")
        return False


# ---------------------------------------------------------------------------
# 2) contextmanager من الصفر
# ---------------------------------------------------------------------------

class _GeneratorContextManager:
    """الـ object اللي بيرجع من my_contextmanager. ده قلب contextlib."""

    def __init__(self, gen: Iterator[Any]) -> None:
        self.gen = gen

    def __enter__(self) -> Any:
        # أول next: الكود قبل yield
        return next(self.gen)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if exc_type is None:
            try:
                next(self.gen)   # الكود بعد yield
            except StopIteration:
                return False
            raise RuntimeError("generator didn't stop")

        # فيه استثناء: بنرميه جوه الـ generator عند نقطة الـ yield
        try:
            self.gen.throw(exc)
        except StopIteration:
            return True          # الـ generator بلع الاستثناء
        except BaseException as raised:
            if raised is exc:
                return False     # نفس الاستثناء: سيب الأصلي يكمل
            raise                # استثناء جديد: ده اللي هيطلع
        raise RuntimeError("generator didn't stop after throw()")


def my_contextmanager(func: Callable[..., Iterator[T]]) -> Callable[..., _GeneratorContextManager]:
    """نسخة مبسطة من contextlib.contextmanager."""

    @wraps(func)
    def helper(*args: Any, **kwargs: Any) -> _GeneratorContextManager:
        return _GeneratorContextManager(func(*args, **kwargs))

    return helper


if __name__ == "__main__":
    log: list[str] = []
    with managed_resource(log, "a"):
        with managed_resource(log, "b"):
            pass
    print("nesting:", log)

    store = {"balance": 100}
    try:
        with Transaction(store) as data:
            data["balance"] = 0
            raise RuntimeError("payment failed")
    except RuntimeError:
        pass
    print("after rollback:", store)

    @my_contextmanager
    def tag(name: str) -> Iterator[str]:
        print(f"<{name}>")
        try:
            yield name
        finally:
            print(f"</{name}>")

    with tag("p") as inner:
        print("inside", inner)
