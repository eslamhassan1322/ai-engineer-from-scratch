# 09 — Modules و Packaging

## المشكلة اللي الموضوع ده بيحلها

`import` هي أول سطر في أي ملف Python، وأكتر حاجة بتاخد وقت في الـ debugging لما تشتغل في مشروع فيه مجلدات. الموضوع ده بيفك: إيه اللي بيحصل لما تكتب `import`، الفرق بين module و package، ليه بعض الملفات بتشتغل لما تشغلها مباشرة وبتبوظ لما تستوردها، وإزاي تعمل CLI صغيرة بـ `python -m`.

## الميكانيزم

### 1. `import` بتعمل إيه

1. بتدوّر على الملف في `sys.path` (المجلد الحالي، بعدين `PYTHONPATH`، بعدين الـ site-packages).
2. لو الملف اتشغّل قبل كده، هتلاقيه في `sys.modules` وترجّعه من غير ما تنفذه تاني.
3. لو جديد: بتنفذ الملف مرة واحدة من فوق لتحت، وبتعمل module object، وبتسجله في `sys.modules`.

ده معناه إن **الكود اللي في مستوى الملف بيتنفذ مرة واحدة بس**. وده اللي بيخلي الـ global state في module مشترك بين كل اللي بيستورده، وهي حاجة لازم تعرفها.

### 2. module مقابل package

- **module**: ملف `.py`.
- **package**: مجلد فيه `__init__.py`، وجواه modules أو packages.

`__init__.py` بيتنفذ أول ما حد يستورد الـ package. ده مكان مناسب لتعريف الـ public API:

```python
from .mathops import add, mul
__all__ = ["add", "mul", "VERSION"]
```

`__all__` بتحدد إيه اللي بيطلع من `from mypkg import *`، وبترشد الـ IDE و الـ linter.

### 3. absolute مقابل relative imports

```python
from mypkg.mathops import add      # absolute: واضح، وبيشتغل من أي مكان
from .mathops import add           # relative: جوه نفس الـ package
```

القاعدة: جوه الـ package استخدم relative، وفي الاختبارات و السكربتات استخدم absolute. الـ relative import بيشتغل بس لما الملف يتحمّل كجزء من package، ومش بيشتغل لو شغّلت الملف مباشرة.

### 4. `if __name__ == "__main__"`

لما تشغّل ملف مباشرة، `__name__` بيبقى `"__main__"`. لما تستورده، `__name__` بيبقى اسم الـ module. عشان كده السطر ده بيمنع الكود إنه يتنفذ وقت الاستيراد.

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

### 5. `python -m` و ليه هي أحسن من `python file.py`

`python -m mypkg.cli` بيشغّل الملف كجزء من الـ package، فالـ relative imports بتشتغل. `python mypkg/cli.py` بيشغّل الملف لوحده، وساعتها `from .mathops import add` بتقع بـ `ImportError`.

## الكود

- `mypkg/__init__.py` — الـ public API و`__all__`.
- `mypkg/mathops.py` — `add` و `mul`، مثال على module عادي.
- `mypkg/cli.py` — CLI بـ `argparse`، و`if __name__ == "__main__"`.
- `packaging_demo.py` — `dynamic_import` بـ `importlib`، و`module_identity` اللي بتثبت إن `sys.modules` بيمنع التنفيذ التاني، و`public_names`.

## الأسئلة

1. لو استوردت نفس الـ module من مكانين، الكود اللي في مستواه بيتنفذ كام مرة؟ وليه؟
2. ليه `python mypkg/cli.py` بتقع بينما `python -m mypkg.cli` بتشتغل؟
3. إيه فايدة `__all__`، وإيه اللي بيحصل لو حطيت فيها اسم مش موجود؟
