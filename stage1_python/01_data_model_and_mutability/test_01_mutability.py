"""اختبارات mutability.py — كل test بيقيس نتيجة معروفة، مش بيقول "الكود اشتغل"."""

from __future__ import annotations

import copy

import pytest

from mutability import (
    MutablePoint,
    Point,
    append_bug,
    append_ok,
    deep_copy,
    rebind_vs_mutate,
)


def test_alias_is_not_a_copy() -> None:
    a = [1, 2]
    b = a
    b.append(3)
    assert a == [1, 2, 3]
    assert a is b


def test_deep_copy_makes_independent_structure() -> None:
    original = {"numbers": [1, [2, 3]], "tags": {"a", "b"}}
    duplicate = deep_copy(original)

    assert duplicate == original
    assert duplicate is not original
    assert duplicate["numbers"] is not original["numbers"]
    assert duplicate["numbers"][1] is not original["numbers"][1]

    duplicate["numbers"][1].append(4)
    assert original["numbers"][1] == [2, 3]


def test_deep_copy_matches_stdlib_copy_deepcopy() -> None:
    original = [{"a": [1, 2]}, (3, [4]), {5, 6}]
    ours = deep_copy(original)
    theirs = copy.deepcopy(original)
    assert ours == theirs

    # ولا عنصر متشارك بين النسختين
    assert ours[0] is not theirs[0]
    assert ours[0]["a"] is not theirs[0]["a"]
    assert ours[1][1] is not theirs[1][1]


def test_deep_copy_handles_cycles() -> None:
    looped: list = [1, 2]
    looped.append(looped)

    duplicate = deep_copy(looped)

    assert duplicate is not looped
    assert duplicate[0] == 1
    assert duplicate[2] is duplicate  # الـ cycle اتحفظ، مش اتنسخ مرتين


def test_deep_copy_preserves_shared_references() -> None:
    shared = [1, 2]
    original = {"first": shared, "second": shared}

    duplicate = deep_copy(original)

    assert duplicate["first"] == [1, 2]
    assert duplicate["first"] is duplicate["second"]  # لسه نفس الـ object


def test_mutable_default_is_shared_across_calls() -> None:
    # بننادي بنفس الـ default في تلات نداءات
    first = append_bug(1)
    second = append_bug(2)

    assert first is second
    assert second == [1, 2]


def test_none_sentinel_creates_fresh_list() -> None:
    assert append_ok(1) == [1]
    assert append_ok(2) == [2]


def test_rebind_vs_mutate() -> None:
    mutated_list, old_tuple = rebind_vs_mutate()
    assert mutated_list == [1, 2, 3, 99]   # الـ list اتعدلت في مكانها
    assert old_tuple == (1, 2)             # الـ tuple القديمة متتغيرتش


def test_equal_objects_are_usable_as_dict_keys() -> None:
    lookup = {Point(1, 2): "found"}
    assert lookup[Point(1, 2)] == "found"
    assert hash(Point(1, 2)) == hash(Point(1, 2))


def test_eq_without_hash_is_unhashable() -> None:
    assert MutablePoint(1, 2) == MutablePoint(1, 2)
    with pytest.raises(TypeError):
        hash(MutablePoint(1, 2))
