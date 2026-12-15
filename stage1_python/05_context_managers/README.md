# 05 — Context Managers

## المشكلة اللي الموضوع ده بيحلها

أي resource بتفتحه لازم يتقفل: ملف، connection، transaction، lock. لو القفل معتمد على إنك تفتكر تنادي `close()` في آخر الدالة، أول `return` أو exception هيسيب الـ resource مفتوح. الـ `with` موجودة عشان تخلي الإغلاق مضمون، ومش كده وبس، هي بتحدد شكل الكود اللي بيتعامل مع الاستثناءات.

## الميكانيزم

### 1. الـ `with` بتترجم لإيه

```python
with open("f.txt") as f:
    data = f.read()
```

بتتحول لحاجة زي:

```python
manager = open("f.txt")
f = manager.__enter__()
try:
    data = f.read()
except BaseException:
    if not manager.__exit__(*sys.exc_info()):
        raise
else:
    manager.__exit__(None, None, None)
```

تلات حاجات مهمة:

- `__enter__` بترجع القيمة اللي بتتسمى بـ `as`.
- `__exit__` بتتنادى **دايماً**، سواء حصل استثناء أو لأ، وسواء فيه `return` أو `break` جوه الـ block.
- لو `__exit__` رجعت `True`، الاستثناء بيتبلع (suppressed). لو رجعت `False` أو `None`، الاستثناء بيكمل طريقه.

### 2. الاستثناءات بتوصل للـ `__exit__` قبل ما تطلع

```python
class Loud:
    def __exit__(self, exc_type, exc, tb):
        print("exit saw:", exc_type.__name__ if exc_type else None)
        return False   # سيب الاستثناء يكمل
```

ده اللي بيخلي `with` مكان طبيعي للـ rollback: بتشوف الخطأ، بتصلّح الحالة، وبعدين تسيبه يكمل.

### 3. `@contextmanager`: الـ generator بقت context manager

```python
@contextmanager
def tag(name):
    print("enter")
    yield name
    print("exit")
```

- الكود قبل `yield` = `__enter__`.
- اللي بعد `yield` = `__exit__`.
- لو حصل استثناء في الـ block، الـ `contextmanager` بتعمل `throw` جوه الـ generator عند نقطة الـ `yield`، فالاستثناء بيظهر جوه الـ `with` كأنه اترمي من `yield`.

عشان كده لو عايز تبلع الاستثناء، بتحوط الـ `yield` بـ `try/except`. ولو سبت الاستثناء يطلع من الـ generator، الـ `with` بيبلعه ويبقى suppressed.

في الكود في الملف `my_contextmanager`، نسخة من الصفر بتوضح الميكانيزم ده بالظبط.

### 4. `with` مش بس للـ cleanup

الـ `with` بتستخدم كمان لـ:

- **transactions**: تعديل في الذاكرة، ولو حصل خطأ ترجع للحالة القديمة.
- **تغيير حالة مؤقت**: `with working_directory(path):` وبعدها ترجع لمكانك.
- **قياس الوقت**: `with Timer() as t:` وبعدها تقرا `t.elapsed`.
- **تجميع موارد متعددة**: `contextlib.ExitStack`.

## الكود

`context_managers.py`:

- `Timer` — بيقيس الوقت ويحفظه في `elapsed`، حتى لو الـ block وقع.
- `Transaction` — `store` في الذاكرة، و rollback لو حصل استثناء.
- `suppress_errors(*types)` — CM بتبلع أنواع محددة بس.
- `_GeneratorContextManager` و `my_contextmanager` — نسخة من الصفر من `contextlib.contextmanager`.
- `managed_resource(log, name)` — CM بيسجل `open` و `close` عشان تشوف الترتيب.

## الأسئلة

1. ليه `__exit__` بترجع `False` مش `None`؟ وإيه اللي بيحصل لو رجعت `True`؟
2. إزاي `@contextmanager` بتبلّغ الـ generator إن فيه استثناء حصل في الـ block؟
3. عايز تعمل 3 معاملات في قاعدة بيانات، ولو أي واحد فيهم فشل ترجع كل حاجة. إزاي الـ `with` بتساعدك؟
