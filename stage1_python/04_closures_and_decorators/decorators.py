"""Closures و decorators: من الـ cell لحد LRU cache مكتوبة من الصفر."""

from __future__ import annotations

import time
from collections import OrderedDict
from functools import wraps
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


# ---------------------------------------------------------------------------
# 1) closures
# ---------------------------------------------------------------------------

def make_counter() -> Callable[[], int]:
    """count بيتحفظ في cell، مش في global ومش في attribute."""
    count = 0

    def increment() -> int:
        nonlocal count
        count += 1
        return count

    return increment


def closure_cells(fn: Callable[..., Any]) -> list[Any]:
    """بترجع قيم الـ cells اللي الدالة شايلاها. أداة تعليمية."""
    if fn.__closure__ is None:
        return []
    return [cell.cell_contents for cell in fn.__closure__]


def late_binding_bug() -> list[Callable[[], int]]:
    """كل الـ lambdas بتشاور على نفس الـ cell، فالكل بيرجع 2."""
    return [lambda: i for i in range(3)]


def late_binding_fixed() -> list[Callable[[], int]]:
    """default argument بيتحسب وقت التعريف، فكل lambda بتاخد قيمتها."""
    return [lambda i=i: i for i in range(3)]


# ---------------------------------------------------------------------------
# 2) decorators
# ---------------------------------------------------------------------------

def count_calls(fn: F) -> F:
    """بيعدّ النداءات ويحفظها على الدالة نفسها."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return fn(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(times: int) -> Callable[[F], F]:
    """decorator بمعاملات: retry(3) بترجع decorator، والـ decorator بتاخد الدالة."""

    def decorator(fn: F) -> F:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    result = fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001 - مقصود: بنعيد أي فشل
                    last_error = exc
                    wrapper.attempts = attempt  # type: ignore[attr-defined]
                else:
                    wrapper.attempts = attempt  # type: ignore[attr-defined]
                    return result
            assert last_error is not None
            raise last_error

        wrapper.attempts = 0  # type: ignore[attr-defined]
        return wrapper  # type: ignore[return-value]

    return decorator


def timer(fn: F) -> F:
    """بيقيس الوقت ويحفظه في last_seconds. الـ finally بتضمن الحفظ حتى لو الدالة وقعت."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            wrapper.last_seconds = time.perf_counter() - start  # type: ignore[attr-defined]

    wrapper.last_seconds = 0.0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


class CallLogger:
    """decorator كـ class: الـ instance نفسها هي الـ wrapper لأنها __call__."""

    def __init__(self, fn: F) -> None:
        self.fn = fn
        self.log: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        wraps(fn)(self)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.log.append((args, kwargs))
        return self.fn(*args, **kwargs)


# ---------------------------------------------------------------------------
# 3) caches
# ---------------------------------------------------------------------------

def my_lru_cache(maxsize: int = 128) -> Callable[[F], F]:
    """FIFO مش LRU حقيقي.

    بيشيل أقدم عنصر *اتضاف*. الـ LRU بيشيل أقدم عنصر *اتستخدم*،
    وده الفرق اللي بيبان في test_lru_keeps_recently_used.
    """

    def decorator(fn: F) -> F:
        cache: dict[tuple[Any, ...], Any] = {}
        stats = {"hits": 0, "misses": 0}

        @wraps(fn)
        def wrapper(*args: Any) -> Any:
            if args in cache:
                stats["hits"] += 1
                return cache[args]
            stats["misses"] += 1
            result = fn(*args)
            if len(cache) >= maxsize:
                oldest_key = next(iter(cache))  # dict بيحفظ ترتيب الإدخال
                del cache[oldest_key]
            cache[args] = result
            return result

        wrapper.cache_info = lambda: {**stats, "size": len(cache)}  # type: ignore[attr-defined]
        return wrapper  # type: ignore[return-value]

    return decorator


def my_lru_cache_true(maxsize: int = 128) -> Callable[[F], F]:
    """LRU حقيقي: move_to_end عند كل hit، و popitem(last=False) عند الإمتلاء."""

    def decorator(fn: F) -> F:
        cache: "OrderedDict[tuple[Any, ...], Any]" = OrderedDict()
        stats = {"hits": 0, "misses": 0}

        @wraps(fn)
        def wrapper(*args: Any) -> Any:
            if args in cache:
                stats["hits"] += 1
                cache.move_to_end(args)
                return cache[args]
            stats["misses"] += 1
            result = fn(*args)
            cache[args] = result
            if len(cache) > maxsize:
                cache.popitem(last=False)
            return result

        wrapper.cache_info = lambda: {**stats, "size": len(cache)}  # type: ignore[attr-defined]
        return wrapper  # type: ignore[return-value]

    return decorator


if __name__ == "__main__":
    counter = make_counter()
    print("counter:", counter(), counter(), counter())
    print("bug  :", [f() for f in late_binding_bug()])
    print("fixed:", [f() for f in late_binding_fixed()])

    @my_lru_cache_true(maxsize=2)
    def slow_square(x: int) -> int:
        print("computing", x)
        return x * x

    slow_square(2), slow_square(3), slow_square(2), slow_square(4)
    print("cache:", slow_square.cache_info())
