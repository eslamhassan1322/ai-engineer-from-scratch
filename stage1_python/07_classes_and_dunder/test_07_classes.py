"""اختبارات classes.py: البروتوكولات، الـ property، الـ ABC، والـ MRO."""

from __future__ import annotations

import pytest

from classes import A, B, C, D, Circle, Shape, Square, Tally, Temperature, Vector


def test_vector_arithmetic() -> None:
    assert Vector(1, 2) + Vector(3, 4) == Vector(4, 6)
    assert Vector(1, 2) * 3 == Vector(3, 6)
    assert 3 * Vector(1, 2) == Vector(3, 6)   # __rmul__
    assert -Vector(1, -2) == Vector(-1, 2)
    assert abs(Vector(3, 4)) == 5.0


def test_vector_returns_notimplemented_for_foreign_types() -> None:
    with pytest.raises(TypeError):
        _ = Vector(1, 2) + 1          # TypeError من الـ interpreter، مش من الكود
    assert Vector.__add__(Vector(1), 1) is NotImplemented


def test_vector_size_mismatch_raises() -> None:
    with pytest.raises(ValueError, match="size mismatch"):
        _ = Vector(1, 2) + Vector(1, 2, 3)


def test_vector_container_protocol() -> None:
    v = Vector(1, 2, 3)
    assert len(v) == 3
    assert v[0] == 1.0
    assert list(v) == [1.0, 2.0, 3.0]
    assert list(reversed(v)) == [3.0, 2.0, 1.0]


def test_repr_is_eval_able() -> None:
    v = Vector(1, 2.5)
    assert repr(v) == "Vector(1.0, 2.5)"
    assert eval(repr(v)) == v


def test_eq_and_hash_contract() -> None:
    assert Vector(1, 2) == Vector(1, 2)
    assert Vector(1, 2) != Vector(2, 1)
    assert hash(Vector(1, 2)) == hash(Vector(1, 2))
    assert {Vector(1, 2): "found"}[Vector(1, 2)] == "found"


def test_slots_remove_the_instance_dict() -> None:
    v = Vector(1)
    assert not hasattr(v, "__dict__")
    with pytest.raises(AttributeError):
        v.new_attribute = 1      # type: ignore[attr-defined]


def test_property_validates_and_keeps_previous_value() -> None:
    t = Temperature(20)
    with pytest.raises(ValueError, match="below absolute zero"):
        t.celsius = -300
    assert t.celsius == 20.0


def test_property_derived_value() -> None:
    assert Temperature(0).fahrenheit == 32.0
    assert Temperature(100).fahrenheit == 212.0


def test_call_classmethod_staticmethod() -> None:
    tally = Tally()
    assert tally("a") == 1
    assert tally("a") == 2
    assert tally["a"] == 2
    assert tally["missing"] == 0

    built = Tally.from_keys(["x", "x", "y"])
    assert len(built) == 2
    assert built["x"] == 2

    assert Tally.is_valid_key("ok") is True
    assert Tally.is_valid_key("   ") is False
    assert Tally.is_valid_key(5) is False


def test_abstract_class_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        Shape()  # type: ignore[abstract]


def test_abstract_method_is_enforced() -> None:
    class Triangle(Shape):
        pass

    with pytest.raises(TypeError):
        Triangle()  # type: ignore[abstract]


def test_describe_uses_the_subclass_area() -> None:
    assert Square(3).describe() == "Square(area=9.00)"
    assert Circle(1).describe().startswith("Circle(area=3.14")


def test_mro_order_and_super_chain() -> None:
    assert [klass.__name__ for klass in D.__mro__] == ["D", "B", "C", "A", "object"]
    assert D().who() == "DBCA"
    assert B().who() == "BA"
    assert A().who() == "A"
