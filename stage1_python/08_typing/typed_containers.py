"""Typing: Protocol، TypedDict، Generic، Literal، Callable — واللي بيتحقق فعلاً."""

from __future__ import annotations

from typing import Any, Callable, Generic, Literal, Protocol, Sequence, TypedDict, TypeVar, runtime_checkable

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1) Generic container
# ---------------------------------------------------------------------------

class Stack(Generic[T]):
    """Stack متكتب. وقت التشغيل هو list، بس الـ type checker بيمنع الخلط."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek from empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return bool(self._items)

    def __repr__(self) -> str:
        return f"Stack({self._items!r})"


# ---------------------------------------------------------------------------
# 2) Protocol: structural typing
# ---------------------------------------------------------------------------

@runtime_checkable
class Sized(Protocol):
    """أي حاجة عندها __len__ بتحقق الـ Protocol ده، من غير وراثة."""

    def __len__(self) -> int: ...


def total_length(items: Sequence[Sized]) -> int:
    return sum(len(item) for item in items)


# ---------------------------------------------------------------------------
# 3) TypedDict و Literal
# ---------------------------------------------------------------------------

class Point(TypedDict):
    x: int
    y: int


Mode = Literal["train", "test"]
_VALID_MODES = ("train", "test")


def run(mode: Mode, epochs: int = 1) -> str:
    """الـ Literal مش بتتحقق وقت التشغيل، فالتحقق الحقيقي مكتوب بإيدنا."""
    if mode not in _VALID_MODES:
        raise ValueError(f"invalid mode: {mode!r}")
    return f"running {mode} for {epochs} epoch(s)"


# ---------------------------------------------------------------------------
# 4) Generic function و Callable و Optional
# ---------------------------------------------------------------------------

def first(items: Sequence[T]) -> T:
    if not items:
        raise IndexError("first() on empty sequence")
    return items[0]


def apply(fn: Callable[[int], int], value: int) -> int:
    return fn(value)


def find_value(mapping: dict[str, int], key: str) -> int | None:
    return mapping.get(key)


def describe(value: Any) -> str:
    return f"{value!r} ({type(value).__name__})"


if __name__ == "__main__":
    stack: Stack[int] = Stack()
    stack.push(1)
    stack.push(2)
    print("stack:", stack, "pop:", stack.pop())

    print("Sized checks:", isinstance([1, 2], Sized), isinstance("abc", Sized), isinstance(5, Sized))
    print("total_length:", total_length([[1, 2], "abc"]))
    print("first:", first([10, 20]), "| apply:", apply(lambda x: x * 3, 7))
    print("find_value:", find_value({"a": 1}, "a"), find_value({"a": 1}, "b"))
    print("run:", run("train", epochs=2))
