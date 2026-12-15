# 02 — Comprehensions و Generators

## المشكلة اللي الموضوع ده بيحلها

سطر واحد بـ comprehension بيبان زي سحر، ولما تحتاج تتعامل مع ملف كبير أو stream مبتحبش تحمّله كله في الذاكرة، بتحتاج تعرف إيه اللي بيحصل جوه. الموضوع ده بيفك الاتنين: الـ comprehension بيتترجم لإيه، والـ generator بيوقف إزاي.

## الميكانيزم

### 1. الـ comprehension مش سطر سحري

```python
squares = [x * x for x in range(5)]
```

دي بتتحول في الـ compile time لحاجة زي دالة مخفية جواها:

```python
result = []
for x in range(5):
    result.append(x * x)
```

فرقين مهمين:

- **الـ scope معزول**: المتغير `x` بيعيش جوه الـ comprehension بس، مش بيسرّب بره. جرب `x` بعد السطر ده في Python 3 وهتلاقي `NameError`. في Python 2 كان بيسرّب، وده كان مصدر bugs، فاتصلح.
- **أسرع من الحلقة العادية**: الـ loop جوه الـ comprehension مكتوب في bytecode مضغوط، وبيستخدم `LIST_APPEND` بدل ما يعمل attribute lookup لـ `append` كل لفة.

نفس الفكرة لـ `{}` (dict) و `()` (set)، و `{k: v for ...}` للـ dict.

### 2. الـ generator: دالة بتوقف في النص

```python
def count_up(n):
    i = 0
    while i < n:
        yield i
        i += 1
```

لما تنادي `count_up(3)` الكود **مش بيشتغل**. بترجع object من نوع `generator`. الكود بيشتغل أول `next()`. عند `yield` الـ frame بيتجمّد (المتغيرات وقيمة `i` بتتحفظ)، وبيتنفذ اللي بعد `yield` لما تطلب العنصر اللي بعده.

الفرق عن `return`: `return` بيقفل الـ frame نهائي، `yield` بيوقفه مؤقتاً.

### 3. Lazy يعني مفيش شغل قبل ما تطلب

```python
def loud_squares(n):
    for i in range(n):
        print("working on", i)
        yield i * i

gen = loud_squares(3)   # مفيش أي print
next(gen)               # working on 0  → وبعدين بيرجع 0
```

ده اللي بيخلي الـ generator هو الحل لما تكون بتقرا ملف 10 جيجا: بتقرا سطر بسطر، والذاكرة ثابتة مهما كان حجم الملف.

### 4. الـ generator بيخلص مرة واحدة

```python
gen = (x for x in range(3))
list(gen)   # [0, 1, 2]
list(gen)   # []  ← خلص، ومش هيرجع من الأول
```

الـ generator iterator، والـ iterator بيمشي للأمام بس. لو محتاج تعيد الـ loop، اعمل generator جديد.

### 5. Pipeline

الـ generators بتتوصل ببعض من غير ما تعمل list في النص:

```python
def parse(lines):
    for line in lines:
        name, score = line.split(",")
        yield name.strip(), int(score)

def passed(records, minimum):
    for name, score in records:
        if score >= minimum:
            yield name, score
```

مفيش list واحدة بتتبني، وكل عنصر بيمشي في الـ pipeline لوحده.

## الكود

`generators.py`:

- `my_map`, `my_filter`, `my_zip`, `my_enumerate` — نسخ من الصفر للـ builtins، كلها generators.
- `take(n, it)` — بتسحب `n` عنصر بالظبط ومش أكتر.
- `fib()` — generator لانهائي، مينفعش تحوّله list.
- `tracked(source, log)` — بتسجل كل عنصر بيتسحب، ودي اللي بنثبت بيها الـ laziness في الـ test.
- `parse_records` و `top_students` — pipeline حقيقي.

## الأسئلة

1. إيه الفرق بين `[x for x in data]` و `(x for x in data)` في الذاكرة والتنفيذ؟
2. ليه `x` بعد الـ comprehension بيدي `NameError`؟ وإيه اللي ده بيحميك منه؟
3. عندك ملف 10 جيجا وعايز تجمع عمود معين منه. ليه `[line.split(",")[2] for line in f]` فكرة سيئة، وإيه البديل؟
