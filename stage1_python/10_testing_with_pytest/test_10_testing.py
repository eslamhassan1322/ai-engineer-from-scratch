"""اختبارات الأدوات نفسها: كل أداة في pytest ليها مثال هنا."""

from __future__ import annotations

from pathlib import Path

import pytest

import sample_functions
from mini_runner import Result, failures, run_suite, summary


# ---------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_text() -> str:
    return "A man, a plan, a canal: Panama"


@pytest.fixture
def numbers() -> list[float]:
    return [1.0, 2.0, 3.0, 4.0]


# ---------------------------------------------------------------------------
# الـ mini runner
# ---------------------------------------------------------------------------

def test_mini_runner_separates_pass_from_fail() -> None:
    def test_passes() -> None:
        assert 1 + 1 == 2

    def test_fails_on_assert() -> None:
        assert 1 + 1 == 3, "math is broken"

    def test_fails_on_exception() -> None:
        raise KeyError("missing")

    def helper_not_a_test() -> None:
        raise AssertionError("should never run")

    results = run_suite(locals())

    assert [(r.name, r.passed) for r in results] == [
        ("test_fails_on_assert", False),
        ("test_fails_on_exception", False),
        ("test_passes", True),
    ]

    # ملاحظة مهمة: pytest بيعيد كتابة الـ assert، فبيضيف نص التعبير على الرسالة.
    # عشان كده بنقارن بداية الرسالة بس، مش الرسالة كلها.
    assert results[0].detail is not None
    assert results[0].detail.startswith("AssertionError: math is broken")
    assert results[1].detail == "KeyError: 'missing'"
    assert results[2].detail is None

    assert summary(results) == "1 passed, 2 failed"
    assert len(failures(results)) == 2


def test_mini_runner_ignores_non_test_names() -> None:
    def check_something() -> None:
        raise AssertionError("must not be collected")

    assert run_suite(locals()) == []


# ---------------------------------------------------------------------------
# parametrize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "text,expected",
    [
        ("racecar", True),
        ("RaceCar", True),
        ("hello", False),
        ("", True),
        ("A man, a plan, a canal: Panama", True),
    ],
)
def test_is_palindrome(text: str, expected: bool) -> None:
    assert sample_functions.is_palindrome(text) is expected


@pytest.mark.parametrize("value,expected", [(0, 0), (1, 1), (2, 4), (3, 9), (-4, 16)])
def test_square(value: int, expected: int) -> None:
    assert value ** 2 == expected


# ---------------------------------------------------------------------------
# raises
# ---------------------------------------------------------------------------

def test_mean_raises_on_empty_list() -> None:
    with pytest.raises(ValueError, match="empty list"):
        sample_functions.mean([])


def test_raises_can_inspect_the_exception() -> None:
    with pytest.raises(ValueError) as info:
        sample_functions.mean([])
    assert str(info.value) == "mean() of empty list"


# ---------------------------------------------------------------------------
# tmp_path و monkeypatch و capsys
# ---------------------------------------------------------------------------

def test_tmp_path_is_a_real_writable_directory(tmp_path: Path) -> None:
    target = tmp_path / "notes.txt"
    target.write_text("hello\n", encoding="utf-8")

    assert target.exists()
    assert target.read_text(encoding="utf-8") == "hello\n"
    assert target.parent == tmp_path


def test_monkeypatch_replaces_and_restores(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sample_functions, "add", lambda a, b: 0)

    assert sample_functions.add(2, 2) == 0

    monkeypatch.undo()
    assert sample_functions.add(2, 2) == 4


def test_monkeypatch_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_MODE", "test")
    import os

    assert os.environ["APP_MODE"] == "test"


def test_capsys_captures_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    print("hello from the test")
    captured = capsys.readouterr()
    assert captured.out == "hello from the test\n"


# ---------------------------------------------------------------------------
# fixtures في الاستخدام
# ---------------------------------------------------------------------------

def test_fixture_injected_by_name(sample_text: str) -> None:
    assert sample_functions.count_words(sample_text) == 7
    assert sample_functions.is_palindrome(sample_text) is True


def test_mean_uses_the_numbers_fixture(numbers: list[float]) -> None:
    assert sample_functions.mean(numbers) == 2.5
