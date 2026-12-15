"""Comprehensions و generators: نسخ من الصفر + pipelines بتشتغل lazy."""

from __future__ import annotations

from typing import Callable, Iterable, Iterator, TypeVar

T = TypeVar("T")
U = TypeVar("U")


# ---------------------------------------------------------------------------
# 1) نسخ من الصفر للـ builtins، كلها generators
# ---------------------------------------------------------------------------

def my_map(func: Callable[[T], U], iterable: Iterable[T]) -> Iterator[U]:
    """زي map بالظبط: مش بتحسب حاجة غير لما حد يطلب."""
    for item in iterable:
        yield func(item)


def my_filter(predicate: Callable[[T], bool], iterable: Iterable[T]) -> Iterator[T]:
    """زي filter: بتعدّي العناصر اللي الـ predicate بيرجع فيها True."""
    for item in iterable:
        if predicate(item):
            yield item


def my_zip(*iterables: Iterable[T]) -> Iterator[tuple[T, ...]]:
    """زي zip: بتوقف أول ما أي iterable يخلص.

    ملاحظة: زي zip الحقيقية، لو واحد منهم خلص، ممكن نكون سحبنا عنصر
    زيادة من اللي قبله. ده سلوك مقصود في zip نفسها.
    """
    iterators = [iter(it) for it in iterables]
    while True:
        values = []
        for iterator in iterators:
            try:
                values.append(next(iterator))
            except StopIteration:
                return
        yield tuple(values)


def my_enumerate(iterable: Iterable[T], start: int = 0) -> Iterator[tuple[int, T]]:
    """زي enumerate، بالـ start اللي إنت عايزه."""
    index = start
    for item in iterable:
        yield index, item
        index += 1


def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """بتسحب n عنصر بالظبط. مش بتسحب n+1 عشان تعرف إن خلصوا."""
    iterator = iter(iterable)
    for _ in range(n):
        try:
            yield next(iterator)
        except StopIteration:
            return


# ---------------------------------------------------------------------------
# 2) generators لانهائية ومحدودة
# ---------------------------------------------------------------------------

def count_up(n: int) -> Iterator[int]:
    """من 0 لـ n-1، بس عنصر عنصر."""
    i = 0
    while i < n:
        yield i
        i += 1


def fib() -> Iterator[int]:
    """لانهائي. لو حاولت تعمله list هتقع، وده طبيعي: لازم take."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def tracked(source: Iterable[T], log: list[T]) -> Iterator[T]:
    """بتسجل كل عنصر بيتسحب فعلاً. دي أداة إثبات الـ laziness في الـ tests."""
    for item in source:
        log.append(item)
        yield item


# ---------------------------------------------------------------------------
# 3) pipeline حقيقي
# ---------------------------------------------------------------------------

def parse_records(lines: Iterable[str]) -> Iterator[tuple[str, int]]:
    """بتقرا سطور بالشكل "name,score" وترجع tuples."""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        name, score = line.split(",")
        yield name.strip(), int(score)


def top_students(lines: Iterable[str], minimum: int = 50, limit: int = 3) -> list[tuple[str, int]]:
    """pipeline كامل: parse -> filter -> take. مفيش list في النص خالص."""
    records = parse_records(lines)
    passed = my_filter(lambda record: record[1] >= minimum, records)
    return list(take(limit, passed))


if __name__ == "__main__":
    print("first 10 fib:", list(take(10, fib())))
    print("squares:", list(my_map(lambda x: x * x, range(5))))
    sample = ["mona,80", "ali,40", "sara,95", "", "omar,50"]
    print("top students:", top_students(sample, minimum=50, limit=2))
