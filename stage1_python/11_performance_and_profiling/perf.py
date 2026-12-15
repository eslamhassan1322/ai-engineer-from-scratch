"""Performance: عدّ العمليات، قياس الوقت، و profiling."""

from __future__ import annotations

import cProfile
import io
import pstats
import sys
import time
from typing import Any, Callable


# ---------------------------------------------------------------------------
# 1) عدّ العمليات: قياس التعقيد من غير ساعة
# ---------------------------------------------------------------------------

def count_ops_quadratic(n: int) -> int:
    """O(n^2): حلقة جوه حلقة."""
    ops = 0
    for _ in range(n):
        for _ in range(n):
            ops += 1
    return ops


def count_ops_linear(n: int) -> int:
    """O(n): حلقة واحدة."""
    ops = 0
    for _ in range(n):
        ops += 1
    return ops


def count_membership_list(n: int) -> int:
    """البحث في list: O(n) لكل عنصر، فالمجموع O(n^2)."""
    data = list(range(n))
    comparisons = 0
    for target in range(n):
        for item in data:
            comparisons += 1
            if item == target:
                break
    return comparisons


def count_membership_set(n: int) -> int:
    """البحث في set: hash + مقارنة واحدة تقريباً، فالمجموع O(n)."""
    data = set(range(n))
    comparisons = 0
    for target in range(n):
        comparisons += 1      # hash + مقارنة
        if target in data:
            comparisons += 0
    return comparisons


# ---------------------------------------------------------------------------
# 2) قياس الوقت
# ---------------------------------------------------------------------------

def bench(func: Callable[..., Any], *args: Any, repeat: int = 3) -> float:
    """أقل زمن من عدة محاولات. الأقل أنضف من المتوسط."""
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        func(*args)
        best = min(best, time.perf_counter() - start)
    return best


def concat_with_plus(parts: list[str]) -> str:
    """كل += بتعمل string جديد وتنسخ اللي قبله: O(n^2)."""
    result = ""
    for part in parts:
        result += part
    return result


def concat_with_join(parts: list[str]) -> str:
    """join بتحسب الطول مرة واحدة وبتبني النتيجة مرة واحدة: O(n)."""
    return "".join(parts)


# ---------------------------------------------------------------------------
# 3) الذاكرة
# ---------------------------------------------------------------------------

class WithDict:
    """class عادي: كل instance شايلة __dict__."""

    def __init__(self, a: int, b: int) -> None:
        self.a = a
        self.b = b


class WithSlots:
    """__slots__ بيلغي الـ __dict__، فالذاكرة أقل والوصول أسرع."""

    __slots__ = ("a", "b")

    def __init__(self, a: int, b: int) -> None:
        self.a = a
        self.b = b


def instance_size(obj: object) -> int:
    """حجم الـ instance الحقيقي.

    sys.getsizeof شغالة shallow: بترجع حجم الـ object نفسه بس، مش حجم
    الحاجات اللي هو بيشاور عليها. الـ __dict__ object منفصل، فالـ class
    العادي بيبان بنفس حجم الـ slots لو قست الـ instance لوحدها.
    عشان كده بنجمع حجم الـ __dict__ لو موجود.
    """
    size = sys.getsizeof(obj)
    instance_dict = getattr(obj, "__dict__", None)
    if instance_dict is not None:
        size += sys.getsizeof(instance_dict)
    return size


# ---------------------------------------------------------------------------
# 4) profiling
# ---------------------------------------------------------------------------

def profile_me(n: int = 2000) -> tuple[int, str]:
    """بيشغّل cProfile ويرجع (النتيجة, تقرير نصي مرتب بالوقت التراكمي)."""
    profiler = cProfile.Profile()
    profiler.enable()
    total = sum(i * i for i in range(n))
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).sort_stats("cumulative")
    stats.print_stats(5)
    return total, stream.getvalue()


def top_functions(n: int = 2000) -> list[tuple[str, int, float]]:
    """بترجع [(اسم الدالة, عدد النداءات, الوقت التراكمي)] مرتبة تنازلياً."""
    profiler = cProfile.Profile()
    profiler.enable()
    _ = sum(i * i for i in range(n))
    profiler.disable()

    rows: list[tuple[str, int, float]] = []
    for (_filename, _line, name), (_cc, ncalls, _tt, cumtime, _callers) in pstats.Stats(profiler).stats.items():
        rows.append((name, ncalls, cumtime))
    rows.sort(key=lambda row: row[2], reverse=True)
    return rows


if __name__ == "__main__":
    print("quadratic 100 ->", count_ops_quadratic(100), "| 200 ->", count_ops_quadratic(200))
    print("linear 100 ->", count_ops_linear(100), "| 200 ->", count_ops_linear(200))
    print("membership list 200 ->", count_membership_list(200))
    print("membership set  200 ->", count_membership_set(200))

    parts = [str(i) for i in range(2000)]
    print("join faster:", bench(concat_with_join, parts) < bench(concat_with_plus, parts))
    print("dict size:", instance_size(WithDict(1, 2)), "| slots size:", instance_size(WithSlots(1, 2)))

    total, report = profile_me()
    print("profile total:", total)
    print("\n".join(report.splitlines()[:8]))
