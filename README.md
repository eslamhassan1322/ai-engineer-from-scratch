# AI Engineer from Scratch

المستودع ده فيه تنفيذ خطة الـ AI Engineer من الصفر، مرحلة مرحلة.

المرحلة الأولى (Python من الداخل) خلصت: 42 ملف في 11 موضوع، و135 test كلهم بيعدّوا.
كود المرحلة بيترفع على المستودع دلوقتي، وأول ما يوصل هتلاقيه في مجلد `stage1_python/` في الجذر.
باقي المراحل لسه ما اتبنتش.

## اللي جوه المرحلة الأولى

42 ملف في 11 موضوع. كل موضوع فيه تلات حاجات: شرح عربي للميكانيزم، كود Python مكتوب من الصفر،
و test حقيقي بيقيس نتيجة معروفة مش بيقول "الكود اشتغل". المجموع 135 test، كلهم بيعدّوا.
المرحلة دي Standard Library بس (ومعاها pytest للاختبار)، من غير أي مكتبة تانية.

| # | الموضوع | بيتكلم عن إيه |
|---|---------|---------------|
| 01 | Data Model و Mutability | كل حاجة object، الفرق بين `is` و `==`، الـ mutable default argument، وعمل deep copy بإيدك |
| 02 | Comprehensions و Generators | الـ comprehension بيتترجم لإيه، والـ generator إزاي بيوقف ويحفظ حاله، والذاكرة |
| 03 | Iterators و Iteration Protocol | `__iter__` و `__next__`، الفرق بين iterable و iterator، و`StopIteration` |
| 04 | Closures و Decorators | الـ closure بيتخزن فين، مشكلة late binding، وعمل `lru_cache` من الصفر |
| 05 | Context Managers | `with` بيتترجم لإيه، suppress الاستثناءات، و rollback، و`contextmanager` مكتوبة بإيدك |
| 06 | Exceptions و Error Handling | hierarchy الاستثناءات، `raise ... from`، retry، وترتيب `finally` |
| 07 | Classes و Dunder Methods | بروتوكول `NotImplemented`، عقد `__eq__` و `__hash__`، properties، `__slots__`، MRO |
| 08 | Typing | annotations مش enforcement، `Protocol`، `TypedDict`، `Generic` و `TypeVar` |
| 09 | Modules و Packaging | `__all__`، absolute و relative imports، `sys.modules`، و CLI صغيرة |
| 10 | Testing بـ pytest | fixtures، parametrize، monkeypatch، وعمل mini test runner بنفسك |
| 11 | Performance و Profiling | عدّ العمليات بدل قياس الوقت، `cProfile`، `__slots__`، و`join` مقابل `+` |

## إزاي تشغل الكود

لما الكود يوصل، هتلاقي في جذر المستودع `stage1_python/` و `pyproject.toml` و `requirements-dev.txt`
و `.gitignore`. نزّل المستودع عندك:

```bash
git clone https://github.com/eslamhassan1322/ai-engineer-from-scratch.git
cd ai-engineer-from-scratch
```

لو مجلد `stage1_python/` لسه مش ظاهر في صفحة المستودع، يبقى الرفع لسه ما خلصش، حدّث الصفحة بعد شوية.

## تشغيل الاختبارات

محتاج Python من 3.10 وطالع و pytest بس.

```bash
python -m venv .venv
# على Windows
.venv\Scripts\activate
# على Linux أو macOS
source .venv/bin/activate

pip install -r requirements-dev.txt
python -m pytest
```

المفروض تشوف:

```
135 passed
```

كل الـ tests بتخلص في أقل من ثانية، ومش محتاجة internet ولا GPU ولا أي data files.

موضوع واحد بس:

```bash
python -m pytest stage1_python/01_data_model_and_mutability -v
```

## إزاي تدرس كل موضوع

1. اقرا `README.md` بتاع الموضوع، فيه الشرح العربي.
2. شغّل الـ test بتاعه وشوفه بيعدّي.
3. اكسر الكود بنفسك: غيّر سطر، شوف الـ test بيقولك إيه، وارجّعه. دي أهم خطوة، لأنها بتحوّل القراية لفهم.
4. جاوب الأسئلة اللي في آخر الـ README قبل ما تعدّي للموضوع اللي بعده.

## حالة المراحل

| # | المرحلة | الحالة |
|---|---------|--------|
| 1 | Python: اللغة من الداخل | ✅ مكتملة، الكود بيترفع |
| 2 | Git و GitHub | ⬜ لم تبدأ |
| 3 | SQL و قواعد البيانات | ⬜ لم تبدأ |
| 4 | Data Analysis | ⬜ لم تبدأ |
| 5 | Math for AI: Linear Algebra, Calculus, Probability | ⬜ لم تبدأ |
| 6 | Data Structures و Algorithms | ⬜ لم تبدأ |
| 7 | Machine Learning من الصفر | ⬜ لم تبدأ |
| 8 | Feature Engineering و Model Evaluation | ⬜ لم تبدأ |
| 9 | Deep Learning من الصفر | ⬜ لم تبدأ |
| 10 | Computer Vision | ⬜ لم تبدأ |
| 11 | NLP و Transformers | ⬜ لم تبدأ |
| 12 | LLMs و Prompting | ⬜ لم تبدأ |
| 13 | Embeddings و RAG | ⬜ لم تبدأ |
| 14 | AI Agents | ⬜ لم تبدأ |
| 15 | FastAPI و Docker و Deployment | ⬜ لم تبدأ |

المراحل من 2 لـ 15 لسه ما اتبنتش. الجدول بيتحدّث أول ما مرحلة تخلص، عشان المستودع يفضل صادق
وما يوعدش بحاجة مش موجودة.

## القاعدة اللي المستودع ماشي عليها

لو المفروض تقدر تشرحه في interview، اعمله من الصفر. لو قيمته في التوصيل مش في الميكانيزم،
استخدم المكتبة الجاهزة. عشان كده المرحلة الأولى كلها Standard Library، وبعدها بندخل المكتبات
في المكان اللي هي فيه الاختيار الصح هندسياً، مش shortcut.
