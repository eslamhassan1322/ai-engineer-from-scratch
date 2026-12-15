"""Classes و dunder methods: بروتوكولات Python الحقيقية."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterator


# ---------------------------------------------------------------------------
# 1) Vector: object بيتصرف زي نوع مدمج
# ---------------------------------------------------------------------------

class Vector:
    __slots__ = ("_values",)

    def __init__(self, *values: float) -> None:
        self._values = tuple(float(v) for v in values)

    # --- الطباعة ---
    def __repr__(self) -> str:
        inner = ", ".join(repr(v) for v in self._values)
        return f"Vector({inner})"

    # --- المقارنة والـ hash ---
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return NotImplemented
        return self._values == other._values

    def __hash__(self) -> int:
        return hash(self._values)

    # --- الحساب ---
    def __add__(self, other: object) -> "Vector":
        if not isinstance(other, Vector):
            return NotImplemented   # مش raise: سيب Python تجرب __radd__
        if len(other) != len(self):
            raise ValueError(f"size mismatch: {len(self)} vs {len(other)}")
        return Vector(*(a + b for a, b in zip(self._values, other._values)))

    def __mul__(self, scalar: object) -> "Vector":
        if not isinstance(scalar, (int, float)) or isinstance(scalar, bool):
            return NotImplemented
        return Vector(*(v * scalar for v in self._values))

    __rmul__ = __mul__

    def __neg__(self) -> "Vector":
        return Vector(*(-v for v in self._values))

    def __abs__(self) -> float:
        return sum(v * v for v in self._values) ** 0.5

    # --- container ---
    def __len__(self) -> int:
        return len(self._values)

    def __getitem__(self, index: int) -> float:
        return self._values[index]

    def __iter__(self) -> Iterator[float]:
        return iter(self._values)


# ---------------------------------------------------------------------------
# 2) property
# ---------------------------------------------------------------------------

class Temperature:
    """الـ validation مش ممكن يتخطى: كل كتابة على celsius بتعدي على الـ setter."""

    def __init__(self, celsius: float = 0.0) -> None:
        self.celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError(f"below absolute zero: {value}")
        self._celsius = float(value)

    @property
    def fahrenheit(self) -> float:
        return self._celsius * 9 / 5 + 32

    def __repr__(self) -> str:
        return f"Temperature({self._celsius!r})"


# ---------------------------------------------------------------------------
# 3) __call__ و classmethod و staticmethod
# ---------------------------------------------------------------------------

class Tally:
    """object بيتنادى زي الدالة، وليه طريقتين إنشاء."""

    def __init__(self) -> None:
        self._counts: dict[str, int] = {}

    def __call__(self, key: str) -> int:
        self._counts[key] = self._counts.get(key, 0) + 1
        return self._counts[key]

    def __getitem__(self, key: str) -> int:
        return self._counts.get(key, 0)

    def __len__(self) -> int:
        return len(self._counts)

    @classmethod
    def from_keys(cls, keys: list[str]) -> "Tally":
        tally = cls()
        for key in keys:
            tally(key)
        return tally

    @staticmethod
    def is_valid_key(key: Any) -> bool:
        return isinstance(key, str) and key.strip() != ""


# ---------------------------------------------------------------------------
# 4) ABC
# ---------------------------------------------------------------------------

class Shape(ABC):
    @abstractmethod
    def area(self) -> float:
        """كل شكل لازم يحسب مساحته."""

    def describe(self) -> str:
        return f"{type(self).__name__}(area={self.area():.2f})"


class Square(Shape):
    def __init__(self, side: float) -> None:
        self.side = side

    def area(self) -> float:
        return self.side ** 2


class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def area(self) -> float:
        return 3.141592653589793 * self.radius ** 2


# ---------------------------------------------------------------------------
# 5) MRO
# ---------------------------------------------------------------------------

class A:
    def who(self) -> str:
        return "A"


class B(A):
    def who(self) -> str:
        return "B" + super().who()


class C(A):
    def who(self) -> str:
        return "C" + super().who()


class D(B, C):
    def who(self) -> str:
        return "D" + super().who()


if __name__ == "__main__":
    v = Vector(1, 2, 3)
    print("vector:", v, "| abs:", abs(v), "| v*2:", v * 2, "| -v:", -v)
    print("repr roundtrip:", eval(repr(v)) == v)
    print("temperature:", Temperature(25).fahrenheit)
    print("tally:", Tally.from_keys(["a", "a", "b"])["a"])
    print("shapes:", Square(3).describe(), Circle(1).describe())
    print("mro:", [klass.__name__ for klass in D.__mro__], "->", D().who())
