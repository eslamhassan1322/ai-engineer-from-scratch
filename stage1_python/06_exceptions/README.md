# 06 — Exceptions و Error Handling

## المشكلة اللي الموضوع ده بيحلها

الفرق بين سكربت بيشتغل مرة وكود بيتشغل في production هو طريقة التعامل مع الفشل. أغلب الكود اللي بيفشل بصمت مش بيقفل على استثناء، هو بيقفله بدري أوي: `except Exception: pass`. الموضوع ده عن إنك تعمل errors بتقول الحقيقة، وتتعامل معاها في المكان الصح.

## الميكانيزم

### 1. الـ hierarchy

```python
BaseException
├── SystemExit
├── KeyboardInterrupt
└── Exception
    ├── ValueError
    ├── TypeError
    └── ... (كل استثناءات المكتبة)
```

- `BaseException` مش بتتقفل. لو قفلت عليها هتمنع `Ctrl+C` من إنه يشتغل.
- `Exception` هي اللي بتتقفل عليها.

اعمل hierarchy بتاعتك:

```python
class AppError(Exception): ...
class ValidationError(AppError): ...
class NotFoundError(AppError): ...
```

الفايدة: الكود اللي برّه يقدر يمسك `AppError` كله، أو يمسك نوع واحد بس، من غير ما يعرف تفاصيل التنفيذ.

### 2. `raise ... from` — السلسلة

```python
try:
    int(raw)
except ValueError as exc:
    raise ConfigError("bad port") from exc
```

من غير `from`، الـ traceback هيقول "During handling of the above exception, another exception occurred". مع `from`، هيقول "The above exception was the direct cause"، والـ `__cause__` بيبقى متحدد. ده بيفرق جداً في debugging: بتبان المشكلة الأصلية مش بس الأعراض.

### 3. EAFP مقابل LBYL

- **LBYL** (Look Before You Leap): `if key in d: value = d[key]`.
- **EAFP** (Easier to Ask Forgiveness than Permission): `try: value = d[key] except KeyError: ...`.

في Python الـ EAFP أنضف في أغلب الحالات، لأن بين الفحص والاستخدام ممكن الحالة تتغير (race condition)، ولأن الاستثناء في الحالة النادرة أرخص من الفحص في كل مرة.

### 4. ترتيب `try / except / else / finally`

```python
try:
    result = risky()      # 1
except ValueError:
    handle()              # 2 (لو حصل ValueError بس)
else:
    use(result)           # 3 (لو مفيش استثناء)
finally:
    cleanup()             # 4 (دايماً، حتى لو فيه return)
```

`else` مش تكرار: هي بتخلي الـ `try` أضيق، فأي `ValueError` جوه `use(result)` مش هيتقفل بالغلط على إنه من `risky()`.

### 5. قواعد عملية

1. متقفلش `Exception` إلا في حدود النظام (top level)، وهناك سجّل وسيب البرنامج يكمل بشكل متحكم فيه.
2. `except Exception: pass` ممنوع. لو مش هتعمل حاجة، اكتب ليه في comment.
3. ارمي استثناء بمعلومة: `raise ValidationError("age must be >= 0, got -5")` مش `raise ValidationError()`.
4. حوّل الاستثناءات عند حدود المكتبة: مكتبة خارجية بترمي `KeyError`؟ في الكود بتاعك ارمي `ConfigError` بـ `from`.
5. `finally` للـ cleanup، مش لـ `return`. الـ `return` جوه `finally` بيبلع الاستثناءات، وده bug خفي.

## الكود

`errors.py`:

- `AppError`, `ValidationError`, `NotFoundError`, `ConfigError` — hierarchy بسيطة.
- `validate_age` — بترمي `ValidationError` فيها اسم الحقل والقيمة.
- `load_port` — بتحوّل `ValueError` من `int()` لـ `ConfigError` بـ `from`.
- `retry_on(exc_types, times)` — decorator بيعيد المحاولة على أنواع محددة بس.
- `my_suppress(*types)` — CM بتبلع أنواع محددة.
- `ordered_steps(log)` — بتثبت ترتيب `try/else/finally`.
- `safe_divide` — النمط التاني: بترجع tuple بدل ما ترمي.

## الأسئلة

1. إيه الفرق بين `except Exception` و `except BaseException`؟ وإمتى كل واحدة صح؟
2. ليه `raise ConfigError(...) from exc` أحسن من `raise ConfigError(...)`؟
3. إمتى ترجع error بدل ما ترميه؟ وإيه اللي بيحدد الاختيار؟
