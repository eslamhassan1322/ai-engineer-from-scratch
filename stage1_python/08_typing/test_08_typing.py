"""اختبارات typed_containers.py: الجزء اللي بيتحقق فعلاً وقت التشغيل."""

from __future__ import annotations

import collections.abc
import typing

import pytest

from typed_containers import (
    Mode,
    Point,
    Sized,
    Stack,
    apply,
    find_value,
    first,
    run,
    total_length,
)


def test_annotations_are_stored_as_metadata() -> None:
    hints = typing.get_type_hints(first)
    assert set(hints) == {"items", "return"}
    # Sequence[T] بترجع collections.abc.Sequence في الـ origin
    assert typing.get_origin(hints["items"]) is collections.abc.Sequence


def test_generic_stack_behaves_like_a_stack() -> None:
    stack: Stack[int] = Stack()
    assert bool(stack) is False
    stack.push(1)
    stack.push(2)
    assert len(stack) == 2
    assert stack.peek() == 2
    assert stack.pop() == 2
    assert stack.pop() == 1
    assert bool(stack) is False


def test_stack_pop_and_peek_on_empty_raise() -> None:
    stack: Stack[str] = Stack()
    with pytest.raises(IndexError):
        stack.pop()
    with pytest.raises(IndexError):
        stack.peek()


def test_generic_subscription_works_at_runtime() -> None:
    # Stack[int] بترجع typing alias، والاستدعاء بيرجع instance عادي
    assert isinstance(Stack[int](), Stack)


def test_protocol_is_structural_not_nominal() -> None:
    assert isinstance([1, 2, 3], Sized)
    assert isinstance("abc", Sized)
    assert isinstance({"a": 1}, Sized)
    assert not isinstance(5, Sized)          # مفيش __len__
    assert not isinstance(object(), Sized)


def test_protocol_used_in_a_signature() -> None:
    assert total_length([[1, 2], "abc", {"k": 1}]) == 2 + 3 + 1


def test_typed_dict_is_a_plain_dict_at_runtime() -> None:
    point = Point(x=1, y=2)
    assert isinstance(point, dict)
    assert point == {"x": 1, "y": 2}
    # مع from __future__ import annotations الـ __annotations__ فيها ForwardRef
    assert set(Point.__annotations__) == {"x", "y"}
    # get_type_hints هي اللي بتحلّها لأنواع حقيقية
    assert typing.get_type_hints(Point) == {"x": int, "y": int}
    assert Point.__required_keys__ == frozenset({"x", "y"})


def test_literal_is_not_enforced_but_our_check_is() -> None:
    assert typing.get_args(Mode) == ("train", "test")
    assert run("train") == "running train for 1 epoch(s)"
    with pytest.raises(ValueError, match="invalid mode"):
        run("nonsense")  # type: ignore[arg-type]


def test_generic_function_and_callable() -> None:
    assert first([10, 20]) == 10
    assert first("abc") == "a"
    with pytest.raises(IndexError):
        first([])
    assert apply(lambda x: x * 3, 7) == 21
    assert apply(len, "1234") == 4      # Callable مش بيتحقق وقت التشغيل


def test_optional_return_value() -> None:
    assert find_value({"a": 1}, "a") == 1
    assert find_value({"a": 1}, "b") is None
