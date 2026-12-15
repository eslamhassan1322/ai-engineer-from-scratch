"""دوال بسيطة عشان نجرب عليها أدوات pytest."""

from __future__ import annotations


def add(a: int, b: int) -> int:
    return a + b


def is_palindrome(text: str) -> bool:
    """بتتجاهل المسافات وحالة الحروف."""
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]


def count_words(text: str) -> int:
    return len(text.split())


def mean(numbers: list[float]) -> float:
    if not numbers:
        raise ValueError("mean() of empty list")
    return sum(numbers) / len(numbers)
