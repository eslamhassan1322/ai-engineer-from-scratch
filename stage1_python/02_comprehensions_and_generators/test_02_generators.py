"""اختبارات generators.py: بتقيس النتيجة والـ laziness، مش بس إن الكود اشتغل."""

from __future__ import annotations

import itertools

from generators import (
    count_up,
    fib,
    my_enumerate,
    my_filter,
    my_map,
    my_zip,
    parse_records,
    take,
    top_students,
    tracked,
)


def test_my_map_matches_builtin() -> None:
    data = [1, 2, 3, 4]
    assert list(my_map(lambda x: x * 2, data)) == list(map(lambda x: x * 2, data))


def test_my_filter_matches_builtin() -> None:
    data = range(10)
    assert list(my_filter(lambda x: x % 2 == 0, data)) == list(filter(lambda x: x % 2 == 0, data))


def test_my_zip_matches_builtin_and_stops_at_shortest() -> None:
    a = [1, 2, 3]
    b = ["a", "b"]
    assert list(my_zip(a, b)) == list(zip(a, b)) == [(1, "a"), (2, "b")]


def test_my_enumerate_honours_start() -> None:
    assert list(my_enumerate(["a", "b"], start=5)) == [(5, "a"), (6, "b")]


def test_generators_are_lazy() -> None:
    log: list[int] = []
    pipeline = tracked(my_map(lambda x: x * 2, range(10)), log)

    assert log == []          # مفيش أي شغل قبل ما نطلب
    assert next(pipeline) == 0
    assert log == [0]         # سحب عنصر واحد بس (tracked بيشوف القيمة بعد الـ map)
    assert next(pipeline) == 2
    assert log == [0, 2]      # عنصرين، مش عشرة


def test_take_pulls_exactly_n_items() -> None:
    log: list[int] = []
    assert list(take(3, tracked(range(100), log))) == [0, 1, 2]
    assert len(log) == 3      # مش 4: take مش بتسحب عنصر زيادة


def test_infinite_generator_works_with_take() -> None:
    assert list(take(5, fib())) == [0, 1, 1, 2, 3]
    assert list(itertools.islice(fib(), 7)) == [0, 1, 1, 2, 3, 5, 8]


def test_generator_is_one_shot() -> None:
    gen = count_up(3)
    assert list(gen) == [0, 1, 2]
    assert list(gen) == []    # خلص، ومش بيرجع من الأول


def test_comprehension_scope_is_isolated() -> None:
    x = "outer"
    squares = [x for x in range(3)]
    assert squares == [0, 1, 2]
    assert x == "outer"       # الـ comprehension مش بسرّب x


def test_parse_records_skips_blank_lines() -> None:
    lines = ["mona,80", "", "ali, 40\n"]
    assert list(parse_records(lines)) == [("mona", 80), ("ali", 40)]


def test_top_students_pipeline() -> None:
    lines = ["mona,80", "ali,40", "sara,95", "omar,50", "hoda,70"]
    assert top_students(lines, minimum=50, limit=2) == [("mona", 80), ("sara", 95)]
    assert top_students(lines, minimum=90) == [("sara", 95)]
