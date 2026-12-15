# 04 — Closures و Decorators

## المشكلة اللي الموضوع ده بيحلها

الـ decorator هو أشهر حاجة بتتقري في كود الناس وبتتحس سحر. الحقيقة إنه دالة بتاخد دالة وبترجع دالة، واللي بيخليه يشتغل هو الـ closure. الموضوع ده بيفك الاتنين، ويوريك أشهر bug فيهم: late binding في الحلقات.

## الميكانيزم

### 1. الـ closure: دالة شايلة معاها متغيرات

```python
def make_counter():
    count = 0
    def increment():
        nonlocal count
        count += 1
        return count
    return increment
```

لما `make_counter()` تخلص، الـ local variable `count` المفروض يموت. بس `increment` لسه بتشاور عليه. Python بتحل ده بحاجة اسمها **cell**: المتغير بيتحفظ في cell، والدالة بتحتفظ بـ reference ليه في `__closure__`.

```python
counter = make_counter()
counter()   # 1
counter()   # 2
counter.__closure__[0].cell_contents   # 2
```

`nonlocal` ضرورية عشان تقول لـ Python إنك بتعدّل متغير من الـ enclosing scope، مش بتعمل local جديد.

### 2. الـ late binding bug

```python
funcs = [lambda: i for i in range(3)]
[f() for f in funcs]   # [2, 2, 2] مش [0, 1, 2]
```

السبب: الـ lambda مش بتاخد قيمة `i` وقت التعريف، بتاخد reference للـ cell. كل الـ lambdas بتشاور على نفس الـ cell، واللي قيمته في الآخر 2.

الحل: default argument، لأنه بيتحسب وقت التعريف:

```python
funcs = [lambda i=i: i for i in range(3)]   # [0, 1, 2]
```

### 3. الـ decorator: مجرد دالة

```python
@timer
def work():
    ...

# بتتترجم لـ:
def work():
    ...
work = timer(work)
```

الـ `timer` بتاخد الدالة الأصلية وبترجع دالة جديدة (wrapper) بتنادي الأصلية. أي حاجة الـ wrapper بتعملها قبل أو بعد النداء هي "الإضافة".

### 4. `functools.wraps` مش رفاهية

من غير `@wraps(fn)`، الدالة بعد التزيين بتبقى اسمها `wrapper`، و`__doc__` بيروح، و`inspect.signature` بيغلط. `wraps` بتنقل `__name__`, `__doc__`, `__module__`, `__qualname__` وبتحدد `__wrapped__` على الدالة الأصلية.

### 5. decorator بمعاملات = تلات مستويات

```python
@retry(times=3)          # 1) retry(times=3) بترجع decorator
def call_api(): ...      # 2) الـ decorator بتاخد الدالة
                         # 3) وبترجع wrapper
```

عشان كده `@retry` و `@retry()` حاجتين مختلفين تماماً.

### 6. الـ LRU cache

`lru_cache` بتخزن نتيجة كل نداء في dict بمفتاح الـ arguments. لما توصل للحد الأقصى، لازم تشيل حاجة. الفرق بين **FIFO** و **LRU**:

- FIFO: بيشيل أقدم عنصر اتضاف.
- LRU: بيشيل أقدم عنصر **اتستخدم**، يعني بيحدّث الترتيب كل مرة الـ cache بتضرب.

في الكود الاتنين موجودين عشان تشوف الفرق في سطرين.

## الكود

`decorators.py`:

- `make_counter` — closure بـ `nonlocal`.
- `late_binding_bug` و `late_binding_fixed` — الـ bug وحله.
- `count_calls` — decorator بسيط بيعدّ النداءات، مع `@wraps`.
- `retry(times)` — decorator بمعاملات.
- `timer` — بيقيس الوقت ويحفظه في `last_seconds`.
- `my_lru_cache` — FIFO من الصفر (وضحت ليه مش LRU حقيقي).
- `my_lru_cache_true` — LRU حقيقي بـ `OrderedDict.move_to_end`.
- `CallLogger` — decorator مكتوب كـ class.

## الأسئلة

1. ليه `[lambda: i for i in range(3)]` كلها بترجع 2؟ وإيه الحلين؟
2. إيه الفرق بين `@retry` و `@retry()`؟
3. ليه `lru_cache` محتاجة تعرف ترتيب الاستخدام، وإيه اللي بيحصل لو نسيت تحدّث الترتيب عند الـ hit؟
