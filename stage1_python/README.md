# المرحلة 1: Python من الداخل

المرحلة دي مش "تعلم Python". إنت خلصت سنة رابعة علوم حاسب، يعني عارف `if` و `for` و `def`. المشكلة اللي إنت قايلها بنفسك إنك مش بتعرف تكتب كود لوحدك وإنك مش فاهم إيه اللي بيحصل تحت. عشان كده المرحلة دي كلها عن **اللغة نفسها**: إزاي بتشتغل جوه، وليه اتبنت بالشكل ده، وإزاي تكتب كود تقدر تدافع عن كل سطر فيه.

كل موضوع في مجلد، وجواه تلات ملفات: `README.md` فيه الشرح، ملف `.py` فيه الكود، و `test_*.py` فيه الاختبار.

## المواضيع بالترتيب

| # | الموضوع | بيتكلم عن إيه | الوقت |
|---|---------|---------------|-------|
| 01 | Data Model و Mutability | كل حاجة object، الفرق بين `is` و `==`، الـ mutable default argument، وعمل deep copy بإيدك | 4-5 ساعات |
| 02 | Comprehensions و Generators | الـ comprehension بيتترجم لإيه، والـ generator إزاي بيوقف ويحفظ حاله، والذاكرة | 3-4 ساعات |
| 03 | Iterators و Iteration Protocol | `__iter__` و `__next__`، الفرق بين iterable و iterator، و`StopIteration` | 3-4 ساعات |
| 04 | Closures و Decorators | الـ closure بيتخزن فين، مشكلة late binding، وعمل `lru_cache` من الصفر | 4-5 ساعات |
| 05 | Context Managers | `with` بيتترجم لإيه، suppress الاستثناءات، و rollback، و`contextmanager` مكتوبة بإيدك | 4-5 ساعات |
| 06 | Exceptions و Error Handling | hierarchy للاستثناءات، `raise ... from`، retry، وترتيب `finally` | 3-4 ساعات |
| 07 | Classes و Dunder Methods | بروتوكول `NotImplemented`، عقد `__eq__` و `__hash__`، properties، `__slots__`، MRO | 5-6 ساعات |
| 08 | Typing | annotations مش enforcement، `Protocol`، `TypedDict`، `Generic` و `TypeVar` | 3-4 ساعات |
| 09 | Modules و Packaging | `__all__`، absolute و relative imports، `sys.modules`، و CLI صغيرة | 3-4 ساعات |
| 10 | Testing بـ pytest | fixtures، parametrize، monkeypatch، وعمل mini test runner بنفسك | 4-5 ساعات |
| 11 | Performance و Profiling | عدّ العمليات بدل قياس الوقت، `cProfile`، `__slots__`، و`join` مقابل `+` | 3-4 ساعات |

المجموع حوالي 42-50 ساعة على 2-3 ساعات في اليوم، يعني أسبوعين ونص تقريباً.

## ترتيب الدراسة

الترتيب اللي فوق مقصود. 01 و 02 و 03 بيفسّروا بعض: الـ generator هو iterator، والـ comprehension هي حلقة. 04 و 05 بيستخدموا closures، و 07 بيستخدم كل اللي قبله. 10 و 11 آخر حاجة لأنهم أدوات هتستخدمها في باقي المراحل.

## تشغيل اختبارات المرحلة

```bat
python -m pytest stage1_python -v
```

## نصيحة واحدة

كل Test هنا بيقيس نتيجة معروفة، مش بيقول "الكود اشتغل خلاص". لما الـ test يفشل، متصلحهوش عشان يعدّي. افهم هو بيفشل ليه.
