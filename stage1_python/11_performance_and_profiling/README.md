# 11 — Performance و Profiling

## المشكلة اللي الموضوع ده بيحلها

"الكود بطيء" جملة من غير معنى. الـ profiling هو اللي بيحوّلها لسؤال محدد: أنهي دالة، بتتنادى كام مرة، وبتاخد كام من المية. والموضوع ده كمان بيوريك إزاي تقيس تعقيد الخوارزمية **من غير** ما تعتمد على ساعة، عشان الـ test ميبقاش flaky.

## الميكانيزم

### 1. الـ Big-O مش كل حاجة، بس بيحدد الشكل

`O(n)` مقابل `O(n^2)`: الفرق مش بيبان على `n = 10`، وبيبقى كل حاجة على `n = 100000`. عشان كده بنقيس **عدد العمليات** مش الوقت لما نكون بنثبت التعقيد:

```python
def count_ops_quadratic(n):
    ops = 0
    for i in range(n):
        for j in range(n):
            ops += 1
    return ops

count_ops_quadratic(100)   # 10000
count_ops_quadratic(200)   # 40000   ← ×4 لما n اتضاعفت
```

لو n اتضاعفت والعمليات اتضاعفت ×4، يبقى `O(n^2)`. لو اتضاعفت ×2، يبقى `O(n)`. القاعدة دي بتتحول لـ test حقيقي، ومش بتتأثر بجهازك ولا بحمل الـ CPU.

### 2. قياس الوقت: `timeit` مش `time.time()`

- `time.time()` ساعتها قابلة للتغيير (NTP، تغيير الوقت اليدوي).
- `time.perf_counter()` monotonic وبدقة عالية، وده اللي تستخدمه لقياس مدة.
- قيس **أقل** زمن من عدة محاولات، مش المتوسط: المتوسط بيتلوث بأي عملية تانية على الجهاز.

### 3. `cProfile`

```python
import cProfile, pstats
cProfile.run("my_function()", "out.prof")
pstats.Stats("out.prof").sort_stats("cumulative").print_stats(10)
```

- `ncalls`: كام مرة اتنادت.
- `tottime`: الوقت جواها هي بس، من غير الدوال اللي بتناديها.
- `cumtime`: الوقت التراكمي مع اللي جواها.

القاعدة: ابدأ من `cumtime` عشان تلاقي الدالة الغالية، وبعدين انزل بـ `tottime` عشان تعرف المشكلة فيها هي ولا في اللي جواها.

### 4. حاجات بتفرق فعلاً في Python

| الحاجة | الغلط | الصح | ليه |
|--------|-------|------|-----|
| بناء نص من أجزاء | `s += part` في loop | `"".join(parts)` | النص immutable، فكل `+=` بتنسخ كل اللي قبله |
| البحث | `x in list` | `x in set` أو `in dict` | list بتقارن عنصر عنصر، set بتحسب hash |
| الذاكرة | class عادي | `__slots__` | من غير `__dict__` لكل instance |

ملاحظة عن القياس: `sys.getsizeof(obj)` شغالة shallow، بترجع حجم الـ object نفسه ومش بتتبع الـ references. الـ `__dict__` object منفصل، فلو قست الـ instance لوحدها هتلاقي الـ class العادي والـ slots بنفس الحجم. عشان كده `instance_size` في الكود بتجمع حجم الـ `__dict__` كمان، وده اللي بيبين الفرق الحقيقي.
| البيانات الكبيرة | list كاملة | generator | عنصر واحد في الذاكرة |
| النداء المتكرر | إعادة الحساب | cache | لو نفس الـ input بيترر |

### 5. الـ premature optimization

متعملش optimization قبل ما تقيس. أغلب الوقت اللي الناس بتضيّعه في تحسين كود مش هو الـ bottleneck. الترتيب الصح: **قيس، حدد، حسّن، قيس تاني**.

## الكود

`perf.py`:

- `count_ops_quadratic(n)` و `count_ops_linear(n)` — عدّ عمليات، نتيجة ثابتة كل مرة.
- `count_membership_list(n)` و `count_membership_set(n)` — نفس الفكرة على البحث.
- `bench(fn, *args, repeat=3)` — أقل زمن من عدة محاولات بـ `perf_counter`.
- `concat_with_plus` و `concat_with_join`.
- `WithDict` و `WithSlots` — مقارنة الذاكرة.
- `profile_me(n)` — `cProfile` + `pstats` وبيرجع أعلى الدوال بالوقت التراكمي.

## الأسئلة

1. ليه `count_ops_quadratic` أحسن من قياس الوقت لما تثبت التعقيد في test؟
2. إيه الفرق بين `tottime` و `cumtime`؟ وأنهي واحدة تبدأ بيها؟
3. ليه `s += part` في loop بطيء، بينما `"".join(parts)` سريع؟
