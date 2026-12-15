# 03 — Iterators و Iteration Protocol

## المشكلة اللي الموضوع ده بيحلها

`for` في Python مش مبنية على indexes. هي مبنية على اتفاق (protocol) بين أي object والـ interpreter. لما تفهم الاتفاق ده، تقدر تخلي أي class بتاعتك تتلف بـ `for`، وتفهم ليه بعض الحاجات بتشتغل مرة واحدة وبعضها بيتكرر.

## الميكانيزم

### 1. الـ `for` بتترجم لإيه

```python
for item in data:
    print(item)
```

بتتحول لـ:

```python
iterator = iter(data)      # بتنادي data.__iter__()
while True:
    try:
        item = next(iterator)   # بتنادي iterator.__next__()
    except StopIteration:
        break
    print(item)
```

عشان كده أي object عنده `__iter__` بيرجع iterator شغال مع `for`. و`StopIteration` مش error، هو الطريقة الرسمية للـ iterator إنه يقول "خلصت".

### 2. iterable مقابل iterator

الفرق ده أهم حاجة في الموضوع:

| | iterable | iterator |
|---|---|---|
| عنده | `__iter__` بترجع iterator جديد | `__next__` و `__iter__` بترجع `self` |
| مثال | `list`, `dict`, `range` | `iter([1,2])`, `generator` |
| تعمل عليه loop مرتين | أيوه | لأ، خلص خلاص |

الـ `list` iterable: كل `for` عليها بيعمل iterator جديد من الأول. الـ generator iterator: هو نفسه الـ iterator، فبعد ما يخلص مفيش حاجة ترجع.

ده مش عيب، ده التصميم. الـ container بيملك البيانات فبيقدر يبدأ من جديد. الـ iterator بيعدّي على مصدر (ملف، شبكة، ذاكرة محدودة) فمينفعش يرجع لورا.

### 3. `iter(callable, sentinel)`

شكل أقل شهرة لـ `iter`، وهو مفيد جداً:

```python
with open("data.txt") as f:
    for line in iter(f.readline, ""):   # بيسحب لحد ما readline ترجع ""
        process(line)
```

بتنادي الـ callable كل مرة، وأول ما ترجع القيمة الـ sentinel بتوقف. مفيدة لما الـ API اللي بتقرا منه مش iterator أصلاً.

### 4. ليه الـ iterator مش بيحتفظ بكل العناصر

الـ iterator بيحتفظ بحالة صغيرة (index، أو frame متجمّد)، مش بالقائمة. عشان كده تقدر تعمل iterator على 10 مليون صف من غير ما تحمّلهم.

## الكود

`iterators.py`:

- `CountDown` — iterator حقيقي: `__iter__` بترجع `self`، و`__next__` بترفع `StopIteration`.
- `CountDownRange` — iterable: كل `__iter__` بترجع iterator جديد، فتشتغل أكتر من مرة.
- `chain_two(a, b)` — بتلف على الأول وبعدين على التاني.
- `read_until_sentinel(read, sentinel)` — نفس فكرة `iter(callable, sentinel)` مكتوبة بإيدك.
- `manual_for(iterable)` — الـ `for` مكتوبة بالـ `iter` و `next` عشان تشوف اللي بيحصل.
- `LazyRange` — بديل صغير لـ `range`: lazy، مع `__len__` و `__getitem__`.

## الأسئلة

1. إيه اللي بيخلي `for` تشتغل على class عملتها بنفسك؟ اكتب أقل عدد من الـ methods.
2. ليه `list(gen)` تاني مرة بترجع `[]` بينما `list(lst)` تاني مرة بترجع نفس العناصر؟
3. إمتى تستخدم `iter(callable, sentinel)` بدل حلقة `while` عادية؟
