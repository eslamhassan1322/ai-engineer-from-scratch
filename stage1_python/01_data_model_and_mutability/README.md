# 01 — Data Model و Mutability

## المشكلة اللي الموضوع ده بيحلها

أشهر bug في Python مش في الخوارزمية، هو في إن إتنين اسماء بيشاوروا على نفس الـ object وإنت فاكر إنهم نسختين. الكود بيعدّي، وبعدين تلاقي list فيها عناصر متكررة من غير ما تعرف مصدرها.

## الميكانيزم

### 1. كل حاجة object، والاسم مجرد label

في Python مفيش "متغير فيه قيمة". فيه object في الـ memory، والاسم (`a`, `b`, `items`) مجرد label بيشاور عليه. كل object ليه تلات حاجات:

- **identity**: عنوانه في الـ memory، بتشوفه بـ `id(obj)`، ومبيتغيرش طول ما الـ object عايش.
- **type**: نوعه، ومبيتغيرش أبداً.
- **value**: القيمة اللي جواه، ودي اللي ممكن تتغير أو لأ حسب النوع.

عشان كده `b = a` مش بتنقل قيمة، هي بتخلي اسمين يشاوروا على نفس الـ object. السطر ده مش بيعمل copy، وهو سبب نص الـ bugs اللي بتقابل أي حد في Python.

```python
a = [1, 2]
b = a          # نفس الـ object
b.append(3)
print(a)       # [1, 2, 3] — لأن a و b نفس الحاجة
```

### 2. `is` مقابل `==`

- `a is b` بتسأل: هو نفس الـ object؟ (بتقارن `id`)
- `a == b` بتنادي `a.__eq__(b)`، يعني بتسأل: القيمتين متساويين؟

`is` للـ `None` والـ singletons بس. متستخدمهاش لمقارنة أرقام أو نصوص، لأن CPython ممكن تعمل cache لأرقام صغيرة فتبان شغالة وتبوظ على أرقام أكبر.

### 3. Mutable و Immutable

| immutable | mutable |
|-----------|---------|
| `int`, `float`, `str`, `tuple`, `frozenset`, `bytes` | `list`, `dict`, `set`, الـ objects بتاعتك |

الفرق العملي: الـ immutable بيتعمل منه object جديد كل مرة تتغير فيها، والـ mutable بيتغير في مكانه.

```python
s = "abc"
s += "d"        # مش تعديل، ده object جديد اتسمى s

t = (1, 2)
t += (3,)       # نفس الكلام: rebind، مش تعديل

lst = [1, 2]
lst += [3]      # دي مختلفة: __iadd__ بتعمل extend في نفس المكان
```

`+=` على list بتنادي `__iadd__` وبتعدّل في نفس الـ object. `+=` على tuple ملهاش `__iadd__` فبتعمل `+` وبعدين rebind. اللي شايف `lst` من بره هيلاقي التغيير، واللي شايف `t` مش هيلاقي حاجة.

### 4. الـ mutable default argument

```python
def append_bug(item, bucket=[]):   # الـ [] بتتعمل مرة واحدة وقت تعريف الدالة
    bucket.append(item)
    return bucket

append_bug(1)   # [1]
append_bug(2)   # [1, 2]  ← نفس الـ list
```

السبب: الـ default values بتتحسب وقت تعريف الدالة وبتتخزن على الـ function object نفسه في `append_bug.__defaults__`. مش بتتعمل من جديد كل نداء. الحل إنك تستخدم `None` كـ sentinel وتعمل الـ list جوه.

### 5. Shallow و Deep Copy

- **shallow copy** (`list(x)`, `x[:]`, `copy.copy`) بتعمل container جديد، بس العناصر اللي جواه لسه نفس الـ objects.
- **deep copy** بتنزل في كل المستويات وتعمل objects جديدة.

الـ deep copy الصح محتاجة **memo**: dict بيخزن `id(old) -> new`. من غيرها أي structure فيها cycle (list جواها نفسها) هتلف لانهائي، وأي object متكرر هيتنسخ مرتين فتفقد العلاقة بينهم.

الكود في `mutability.py` فيه `deep_copy` مكتوبة من الصفر بالـ memo، وبتشتغل على list و dict و set و tuple.

## الكود

`mutability.py`:

- `deep_copy(obj)` — النسخة اليدوية، مع memo للـ cycles.
- `append_bug` و `append_ok` — الـ default argument بالطريقة الغلط والصح.
- `rebind_vs_mutate()` — بيوريك الفرق بين `+=` على list و `+=` على tuple.
- `Point` — class بـ `__eq__` و `__hash__` متفقين، فبيشتغل كـ dict key.
- `MutablePoint` — نفس الحاجة من غير `__hash__`، فبيبقى unhashable.

## الأسئلة

1. `b = a` مش بتعمل copy. إزاي تعمل نسخة مستقلة من list جواها list جواها dict؟
2. إيه اللي بيحصل بالظبط لما تنادي `append_bug(1)` تلات مرات؟ وفين بتتخزن الـ `[]`؟
3. ليه `tuple` جواها `list` مش hashable؟ وإيه علاقة ده بإن `list` مينفعش تكون dict key؟
