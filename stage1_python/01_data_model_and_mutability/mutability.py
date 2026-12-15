"""Data model و mutability: identity، و deep copy مكتوبة من الصفر.

كل الدوال هنا Standard Library فقط، وكل واحدة ليها test في test_01_mutability.py.
"""

from __future__ import annotations

from typing import Any


# ---------------------------------------------------------------------------
# 1) deep copy من الصفر
# ---------------------------------------------------------------------------

def deep_copy(obj: Any, _memo: dict[int, Any] | None = None) -> Any:
    """نسخة كاملة من obj، كل المستويات.

    الـ _memo هو dict من id(old) -> new. من غيره:
    - أي structure فيها cycle (list جواها نفسها) هتلف لانهائي.
    - أي object متكرر مرتين هيتنسخ مرتين، فنفقد إنهم كانوا نفس الحاجة.
    """
    if _memo is None:
        _memo = {}

    obj_id = id(obj)

    # شفناه قبل كده؟ رجّع النسخة اللي عملناها بدل ما نعمل واحدة جديدة.
    if obj_id in _memo:
        return _memo[obj_id]

    if isinstance(obj, list):
        # بنسجل النسخة في الـ memo *قبل* ما ننزل جوه العناصر،
        # عشان لو فيه cycle نلاقيها مسجلة.
        new_list: list[Any] = []
        _memo[obj_id] = new_list
        for item in obj:
            new_list.append(deep_copy(item, _memo))
        return new_list

    if isinstance(obj, dict):
        new_dict: dict[Any, Any] = {}
        _memo[obj_id] = new_dict
        for key, value in obj.items():
            new_dict[deep_copy(key, _memo)] = deep_copy(value, _memo)
        return new_dict

    if isinstance(obj, set):
        new_set: set[Any] = set()
        _memo[obj_id] = new_set
        for item in obj:
            new_set.add(deep_copy(item, _memo))
        return new_set

    if isinstance(obj, tuple):
        # ملاحظة صادقة: الـ tuple اللي جواها cycle مباشرة (tuple -> list -> نفس الـ tuple)
        # مش بتتحل بالطريقة دي، لأن الـ tuple immutable وبيتعمل بعد ما نخلص عناصره.
        # copy.deepcopy نفسها بتتعامل مع الحالة دي بحيلة زيادة.
        new_tuple = tuple(deep_copy(item, _memo) for item in obj)
        _memo[obj_id] = new_tuple
        return new_tuple

    # int, str, float, bool, None... immutable، فمفيش داعي ننسخها.
    return obj


# ---------------------------------------------------------------------------
# 2) الـ mutable default argument
# ---------------------------------------------------------------------------

def append_bug(item: Any, bucket: list[Any] = []) -> list[Any]:  # noqa: B006
    """الطريقة الغلط. الـ [] بتتعمل مرة واحدة وقت تعريف الدالة."""
    bucket.append(item)
    return bucket


def append_ok(item: Any, bucket: list[Any] | None = None) -> list[Any]:
    """الطريقة الصح. None هي الـ sentinel، والـ list بتتعمل كل نداء."""
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


# ---------------------------------------------------------------------------
# 3) rebind مقابل mutate
# ---------------------------------------------------------------------------

def rebind_vs_mutate() -> tuple[list[int], tuple[int, ...]]:
    """+= على list بتعدّل في نفس المكان، و += على tuple بتعمل rebind."""
    lst = [1, 2]
    lst_alias = lst
    lst += [3]            # __iadd__ -> extend in place
    lst_alias.append(99)  # عشان نثبت إنهم نفس الـ object

    tup = (1, 2)
    tup_alias = tup
    tup += (3,)           # مفيش __iadd__، فده object جديد اتسمى tup
    return lst, tup_alias  # lst فيها 99، و tup_alias لسه (1, 2)


# ---------------------------------------------------------------------------
# 4) عقد __eq__ و __hash__
# ---------------------------------------------------------------------------

class Point:
    """قيمتين متساويتين لازم يكون ليهم نفس الـ hash، وإلا الـ dict هيبوظ."""

    __slots__ = ("x", "y")

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"Point({self.x!r}, {self.y!r})"


class MutablePoint:
    """نفس Point بس من غير __hash__.

    في Python، أول ما تعرّف __eq__ من غير __hash__، الـ __hash__ بيتبقى None،
    فالـ object بيبقى unhashable. ده مقصود: object بيتغير مينفعش يكون dict key.
    """

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MutablePoint):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)


if __name__ == "__main__":
    nested = {"numbers": [1, [2, 3]], "tags": {"a"}}
    copy_of_nested = deep_copy(nested)
    copy_of_nested["numbers"][1].append(4)
    print("original:", nested)
    print("copy    :", copy_of_nested)
    print("append_bug:", append_bug(1), append_bug(2))
    print("rebind_vs_mutate:", rebind_vs_mutate())
    print("lookup by equal key:", {Point(1, 2): "found"}[Point(1, 2)])
