# 10 — Testing بـ pytest

## المشكلة اللي الموضوع ده بيحلها

إنت بتكتب كود ومش عارف إذا كان صح، فبتشغّله وتشوف الـ output. ده شغل مرة أو مرتين، بعد كده بيبقى تخمين. الـ tests هي اللي بتحوّل "شكله شغال" لـ "مثبت إنه شغال"، وهي أهم فرق بين كود طالب وكود حد بيشتغل.

## الميكانيزم

### 1. pytest بيلاقي الاختبارات إزاي

- بيدوّر في الملفات اللي اسمها `test_*.py` أو `*_test.py`.
- جوه الملف، بيلاقي الدوال اللي اسمها `test_*`.
- بيلاقي الـ classes اللي اسمها `Test*` (بس مش اللي فيها `__init__`).

ملحوظة: الدالة اللي اسمها `check_something` مش هتتنفذ، حتى لو جواها asserts.

### 2. `assert` مش بيتبلع

في Python العادي، لو شغّلت بـ `-O` (optimize)، الـ `assert` بيتشال من الكود. عشان كده متستخدمهاش للتحقق من input المستخدم. لكن في الـ tests، pytest بيعمل **assert rewriting**: بيعدّل الـ bytecode عشان لما الـ assert يفشل يقولك قيم الطرفين بالظبط.

```
assert add(2, 2) == 5
E   assert 4 == 5
E    +  where 4 = add(2, 2)
```

### 3. fixtures

```python
@pytest.fixture
def sample_text() -> str:
    return "the quick brown fox"

def test_words(sample_text):     # pytest بيمرر الـ fixture بالاسم
    assert len(sample_text.split()) == 4
```

الـ fixture بتشتغل قبل الـ test، وبتقدر تعمل setup و teardown (بـ `yield`). الـ scope بيحدد كام مرة بتتعمل: `function` (الافتراضي)، `module`، `session`.

### 4. parametrize

```python
@pytest.mark.parametrize("value,expected", [(1, 1), (2, 4), (3, 9)])
def test_square(value, expected):
    assert value ** 2 == expected
```

كل حالة بتظهر كـ test منفصل، فبتعرف بالظبط أي input فشل.

### 5. أدوات بتوفر وقت

- `pytest.raises(ValueError, match="...")` — بتتأكد إن الاستثناء اترمي، والـ match بيتحقق من الرسالة.
- `tmp_path` — مجلد مؤقت لكل test، آمن على Windows.
- `monkeypatch` — بتغيّر attribute أو environment variable مؤقتاً، وبترجّعه بعد الـ test.
- `capsys` — بتقرا اللي اتطبع على stdout/stderr.

### 6. إزاي test framework بيشتغل من جوه

`mini_runner.py` فيه نسخة صغيرة (60 سطر) من اللي pytest بيعمله: بيلاقي الدوال اللي اسمها `test_*`، بينفذها، بيمسك `AssertionError` والاستثناءات التانية، وبيرجع تقرير. لما تشوفه، pytest بيبقى مجرد نسخة أكبر وأذكى من نفس الفكرة.

## الكود

- `sample_functions.py` — أربع دوال بسيطة (`add`, `is_palindrome`, `count_words`, `mean`) عشان نجرب عليها.
- `mini_runner.py` — `run_suite` و`summary`، test runner مكتوب من الصفر.
- `test_10_testing.py` — الاختبارات، وفيها مثال لكل أداة: fixture، parametrize، tmp_path، monkeypatch، capsys، و`pytest.raises`.

## الأسئلة

1. إيه اللي بيخلي دالة تتنفذ كـ test، وإيه اللي بيخليها تتجاهل؟
2. إمتى تستخدم `monkeypatch` بدل ما تعدّل الكود نفسه؟
3. ليه بنكتب test للـ test runner نفسه؟ وإيه اللي ده بيقول عن الثقة في الأدوات؟
