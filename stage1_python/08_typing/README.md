# 08 — Typing

## المشكلة اللي الموضوع ده بيحلها

الـ type hints في Python مش بتتنفذ وقت التشغيل. `def f(x: int) -> int` بتقبل string وهي مبسوطة. عشان كده ناس كتير بتقول "الـ typing ملهاش لازمة". الحقيقة إن قيمتها في مكان تاني: بتمنع bugs قبل ما تشغّل الكود، وبتوثّق العقد بين الأجزاء، وبتخلي الـ editor و الـ IDE يفهموا كودك.

## الميكانيزم

### 1. الـ annotation مجرد metadata

```python
def add(a: int, b: int) -> int:
    return a + b

add("x", "y")   # "xy" — مفيش أي خطأ
add.__annotations__   # {'a': <class 'int'>, 'b': <class 'int'>, 'return': <class 'int'>}
```

الـ annotations بتتخزن في `__annotations__` وبتتحسب وقت تعريف الدالة (إلا لو كتبت `from __future__ import annotations`، فبتتخزن كنصوص وبتتحل عند الطلب بـ `typing.get_type_hints`).

القيمة الحقيقية بتيجي من أداة تحليل ساكن زي `mypy` أو `pyright`. الأدوات دي مش من ضمن المتطلبات هنا (المرحلة كلها Standard Library + pytest)، فالـ tests هنا بتثبت الجزء اللي بيشتغل وقت التشغيل بس، وده مقصود ومكتوب صريح.

### 2. `Optional` و `Union`

```python
def find(key: str) -> int | None:   # نفس Optional[int]
    ...
```

`int | None` (من 3.10) أنضف من `Optional[int]`. معناها: إما int أو None. لو الـ return ممكن يكون None، لازم تقولها، عشان اللي بينادي يتعامل مع الحالة.

### 3. `Protocol`: structural typing

```python
class Sized(Protocol):
    def __len__(self) -> int: ...
```

ده مش وراثة. أي class عندها `__len__` بتحقق الـ Protocol، حتى لو مش عارفة حاجة عنه. ده الـ "duck typing" بس موثّق ومتحقَّق منه.

`@runtime_checkable` بيخليك تقدر تعمل `isinstance(obj, Sized)` وقت التشغيل، بس بيتأكد من وجود الأسماء بس مش من أنواع الـ arguments.

ملاحظة عملية: مع `from __future__ import annotations` (وهي مستخدمة في كل ملفات المستودع)، الـ `__annotations__` بتتخزن نصوص أو `ForwardRef` مش أنواع. عشان تحصل على الأنواع الحقيقية استخدم `typing.get_type_hints(obj)`.

### 4. `TypedDict`

```python
class Point(TypedDict):
    x: int
    y: int
```

لما تكون بتشتغل مع dict جاي من JSON أو API. وقت التشغيل `Point(x=1, y=2)` هي dict عادي تماماً، بس الـ type checker بيقدر يلقط `point["z"]`.

### 5. `Generic` و `TypeVar`

```python
T = TypeVar("T")

class Stack(Generic[T]):
    def push(self, item: T) -> None: ...
    def pop(self) -> T: ...
```

`Stack[int]` و`Stack[str]` نفس الـ class وقت التشغيل، بس الـ type checker بيتعامل معاهم كأنواع مختلفة. الفايدة إن `stack_int.push("x")` يبان كخطأ.

### 6. `Literal`

```python
Mode = Literal["train", "test"]
```

بتحصر القيم المسموحة في قيم معينة. وقت التشغيل مفيش تحقق، فلو محتاج تحقق فعلي اكتبه بنفسك (زي ما `run` بتعمل هنا).

## الكود

`typed_containers.py`:

- `Stack(Generic[T])` — stack متكتب بالكامل.
- `Sized(Protocol)` — structural typing مع `runtime_checkable`.
- `Point(TypedDict)` — شكل dict من API.
- `Mode = Literal[...]` و `run(mode)` — مع تحقق فعلي وقت التشغيل.
- `first(items: Sequence[T]) -> T` — generic function.
- `apply(fn: Callable[[int], int], value)` — Callable.
- `find_value(mapping, key) -> int | None` — Optional.

## الأسئلة

1. لو الـ type hints مش بتتنفذ وقت التشغيل، إيه اللي بيمنع الأخطاء بالظبط؟
2. إيه الفرق بين `Protocol` و الوراثة العادية؟ وإمتى تختار كل واحدة؟
3. ليه `TypedDict` أنسب من `dict[str, int]` لما تتعامل مع JSON؟
