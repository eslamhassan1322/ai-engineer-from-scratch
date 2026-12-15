"""Test runner صغير: ده اللي pytest بيعمله، مبسّط جداً.

بيلاقي الدوال اللي اسمها test_* في namespace، بينفذها،
وبيمسك الـ AssertionError والاستثناءات التانية، وبيرجع تقرير.
"""

from __future__ import annotations

from typing import Any, Callable, NamedTuple


class Result(NamedTuple):
    name: str
    passed: bool
    detail: str | None


def discover(namespace: dict[str, Any]) -> list[tuple[str, Callable[[], Any]]]:
    """بترجع الدوال اللي اسمها test_*، مرتبة بالاسم عشان النتيجة تكون ثابتة."""
    found = []
    for name in sorted(namespace):
        obj = namespace[name]
        if name.startswith("test_") and callable(obj):
            found.append((name, obj))
    return found


def run_suite(namespace: dict[str, Any]) -> list[Result]:
    results: list[Result] = []
    for name, func in discover(namespace):
        try:
            func()
        except AssertionError as exc:
            results.append(Result(name, False, f"AssertionError: {exc}"))
        except Exception as exc:  # noqa: BLE001 - الـ runner بيمسك أي فشل
            results.append(Result(name, False, f"{type(exc).__name__}: {exc}"))
        else:
            results.append(Result(name, True, None))
    return results


def summary(results: list[Result]) -> str:
    passed = sum(1 for result in results if result.passed)
    failed = len(results) - passed
    return f"{passed} passed, {failed} failed"


def failures(results: list[Result]) -> list[Result]:
    return [result for result in results if not result.passed]
