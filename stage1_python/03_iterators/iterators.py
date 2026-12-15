"""Iteration protocol: iterable و iterator، و for مكتوبة من الصفر."""

from __future__ import annotations

from typing import Callable, Iterable, Iterator, TypeVar

T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1) iterator حقيقي
# ---------------------------------------------------------------------------

class CountDown:
    """iterator: بيعدّ نازل من start لـ 1، وبعدين StopIteration.

    لاحظ إن __iter__ بترجع self. ده اللي بيخلي الـ for تشتغل عليه،
    وده كمان اللي بيخليه one-shot.
    """

    def __init__(self, start: int) -> None:
        self.current = start

    def __iter__(self) -> "CountDown":
        return self

    def __next__(self) -> int:
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value


# ---------------------------------------------------------------------------
# 2) iterable (مش iterator): بيقدر يعمل loop أكتر من مرة
# ---------------------------------------------------------------------------

class CountDownRange:
    """iterable: __iter__ بترجع iterator جديد كل مرة، فالـ loop بتتكرر."""

    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self) -> CountDown:
        return CountDown(self.start)

    def __len__(self) -> int:
        return self.start


def chain_two(first: Iterable[T], second: Iterable[T]) -> Iterator[T]:
    """بتلف على الأول بالكامل، وبعدين على التاني. مفيش list في النص."""
    for item in first:
        yield item
    for item in second:
        yield item


def read_until_sentinel(read: Callable[[], T], sentinel: T) -> Iterator[T]:
    """نفس فكرة iter(callable, sentinel) مكتوبة بإيدك."""
    while True:
        value = read()
        if value == sentinel:
            return
        yield value


def manual_for(iterable: Iterable[T]) -> list[T]:
    """الـ for بتترجم لإيه بالظبط: iter ثم next لحد StopIteration."""
    iterator = iter(iterable)
    collected: list[T] = []
    while True:
        try:
            collected.append(next(iterator))
        except StopIteration:
            return collected


# ---------------------------------------------------------------------------
# 3) بديل صغير لـ range
# ---------------------------------------------------------------------------

class LazyRange:
    """lazy و re-iterable: مش بيحتفظ بالعناصر، وبس بيولدها وقت الطلب."""

    def __init__(self, n: int) -> None:
        self.n = n

    def __iter__(self) -> Iterator[int]:
        index = 0
        while index < self.n:
            yield index
            index += 1

    def __len__(self) -> int:
        return self.n

    def __getitem__(self, index: int) -> int:
        if index < 0:
            index += self.n
        if not 0 <= index < self.n:
            raise IndexError(index)
        return index


if __name__ == "__main__":
    print("CountDown:", list(CountDown(3)))
    counter = CountDownRange(3)
    print("first pass:", list(counter), "second pass:", list(counter))
    print("manual_for:", manual_for(CountDownRange(4)))
    print("chain:", list(chain_two([1, 2], "ab")))
    print("LazyRange:", list(LazyRange(4)), "len:", len(LazyRange(4)), "[-1]:", LazyRange(4)[-1])
