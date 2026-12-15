# 07 — Classes و Dunder Methods

## المشكلة اللي الموضوع ده بيحلها

أغلب الـ classes اللي بتتكتب في الجامعة هي `__init__` وبس. الـ dunder methods هي اللي بتخلي الـ object بتاعك يتعامل زي الأنواع المدمجة: يتجمع، يتقارن، يتطبع، يبقى dict key، يتلف عليه بـ `for`. من غيرها الكود بيبقى مليان `.get_value()` و `.add_to()`.

## الميكانيزم

### 1. `__init__` مش بيعمل object

`__new__` هي اللي بتعمل الـ object، و`__init__` بتهيّئه. `__new__` بتستخدمها لما تحتاج تتحكم في الإنشاء نفسه: singleton، subclass من نوع immutable زي `tuple`، أو مصنع بترجع نوع مختلف.

### 2. أهم الـ dunder methods

| method | بيتنادى إمتى | لازم ترجع |
|--------|---------------|-----------|
| `__repr__` | في الـ debugger والـ REPL | نص يوضح الـ object، ويفضّل يكون `eval`-able |
| `__str__` | في `print` و `f"{obj}"` | نص للمستخدم |
| `__eq__` | `==` | `True` / `False` / `NotImplemented` |
| `__hash__` | `hash()` و dict/set | int |
| `__len__` | `len()` | int غير سالب |
| `__getitem__` | `obj[i]` | العنصر |
| `__iter__` | `for` و `list()` | iterator |
| `__add__` | `+` | object جديد |
| `__call__` | `obj()` | أي حاجة |
| `__enter__`/`__exit__` | `with` | — |

### 3. بروتوكول `NotImplemented`

```python
class Vector:
    def __add__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented    # مش raise
        ...
```

`NotImplemented` مش استثناء. هي إشارة للـ interpreter: "أنا مش عارف أتعامل مع النوع ده، جرّب `other.__radd__`". لو مفيش حاجة عارفة، Python بترمي `TypeError` برسالة واضحة.

لو رميت `AttributeError` أو `TypeError` بنفسك جوه `__add__`، بتكسر البروتوكول: أي نوع تاني كان ممكن يتعامل معاك مش هياخد فرصته. وده الفرق بين `Vector + 1` اللي بيرمي `TypeError: unsupported operand type(s)` و`Vector + numpy_array` اللي بيشتغل.

### 4. عقد `__eq__` و `__hash__`

- `a == a` دايماً True (reflexive).
- `a == b` يبقى `b == a` (symmetric).
- لو `a == b`، لازم `hash(a) == hash(b)`.
- لو عرّفت `__eq__` من غير `__hash__`، Python بتخلي `__hash__ = None`، فالـ object بيبقى unhashable. ده صح: object بيتغير مينفعش يبقى dict key.

### 5. `property`: attribute بميكانيزم جواه

```python
@property
def celsius(self): return self._celsius

@celsius.setter
def celsius(self, value):
    if value < -273.15:
        raise ValueError("below absolute zero")
    self._celsius = float(value)
```

اللي بيستخدم الـ class بيشوف `obj.celsius = 25` كأنه attribute عادي، بس جواه فيه تحقق. الفايدة إن الـ validation مش ممكن يتخطى، لأن مفيش طريقة تانية تكتب القيمة.

### 6. `__slots__`

الـ object العادي بيحمل `__dict__`، وده dict لكل instance. `__slots__` بيلغي الـ dict ويحفظ الأسماء في slots ثابتة: ذاكرة أقل ووصول أسرع، بس مينفعش تضيف attributes جديدة. مفيدة لما تعمل ملايين الـ objects.

### 7. MRO

```python
class D(B, C): ...
D.__mro__   # (D, B, C, A, object)
```

`super()` مش "الأب"، هي "اللي بعده في الـ MRO". عشان كده مع الـ multiple inheritance، `super()` بتمشي في سلسلة مرتّبة، والـ diamond problem بتتحل بترتيب واحد ثابت.

## الكود

`classes.py`:

- `Vector` — `__add__` بـ `NotImplemented`، `__mul__`، `__eq__`، `__hash__`، `__len__`، `__getitem__`، `__iter__`، `__abs__`، `__neg__`، `__repr__` قابل لـ `eval`، و`__slots__`.
- `Temperature` — property بـ validation، و `fahrenheit` محسوبة.
- `Tally` — `__call__`، `@classmethod`، `@staticmethod`.
- `Shape` — ABC بـ `@abstractmethod`، و `Square` و `Circle`.
- `A`, `B`, `C`, `D` — MRO و `super()`.

## الأسئلة

1. ليه `__add__` بترجع `NotImplemented` بدل ما ترمي `TypeError`؟
2. إيه اللي بيحصل لما تعرّف `__eq__` من غير `__hash__`؟ وليه ده صح؟
3. `super()` في `class D(B, C)` بتنادي إيه بالظبط؟ وليه مش "الأب"؟
