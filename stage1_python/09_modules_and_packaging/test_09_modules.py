"""اختبارات الـ package: الاستيراد، __all__، الكاش، والـ CLI."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

import mypkg
import mypkg.mathops
from mypkg import add, mul
from packaging_demo import dynamic_import, module_file, module_identity, public_names

TOPIC_DIR = Path(__file__).resolve().parent


def test_package_exports_what_it_declares() -> None:
    assert mypkg.__all__ == ["add", "mul", "VERSION"]
    assert add(2, 3) == 5
    assert mul(2, 3) == 6
    assert mypkg.VERSION == "0.1.0"


def test_star_import_only_brings_all_names() -> None:
    namespace: dict[str, object] = {}
    exec("from mypkg import *", namespace)  # noqa: S102 - مقصود للاختبار
    imported = {name for name in namespace if not name.startswith("__")}
    assert imported == {"add", "mul", "VERSION"}


def test_import_is_cached_in_sys_modules() -> None:
    same_object, in_sys_modules = module_identity("mypkg.mathops")
    assert same_object is True
    assert in_sys_modules is True
    assert dynamic_import("mypkg.mathops") is mypkg.mathops


def test_public_names_reads_all() -> None:
    assert public_names("mypkg") == ["add", "mul", "VERSION"]
    assert public_names("mypkg.mathops") == []   # مفيش __all__ هنا


def test_module_file_points_to_the_real_file() -> None:
    assert module_file("mypkg.mathops").endswith("mathops.py")


def test_cli_runs_through_python_dash_m() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "mypkg.cli", "2", "3"],
        cwd=TOPIC_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "5"


def test_cli_honours_the_op_flag() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "mypkg.cli", "4", "5", "--op", "mul"],
        cwd=TOPIC_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.stdout.strip() == "20"


def test_importing_the_cli_module_prints_nothing() -> None:
    result = subprocess.run(
        [sys.executable, "-c", "import mypkg.cli"],
        cwd=TOPIC_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == ""      # الـ __main__ guard شغال


def test_running_the_module_file_directly_fails_on_relative_import() -> None:
    # python mypkg/cli.py بيدّي ImportError لأن الـ package context مش موجود
    result = subprocess.run(
        [sys.executable, str(TOPIC_DIR / "mypkg" / "cli.py"), "2", "3"],
        cwd=TOPIC_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "ImportError" in result.stderr or "attempted relative import" in result.stderr


def test_invalid_op_exits_with_usage_error() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "mypkg.cli", "2", "3", "--op", "div"],
        cwd=TOPIC_DIR,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2      # argparse بيستخدم 2 لأخطاء الاستخدام
    assert "invalid choice" in result.stderr


def test_add_is_reachable_from_both_paths() -> None:
    assert mypkg.mathops.add(1, 1) == 2
    assert add(1, 1) == 2
    with pytest.raises(AttributeError):
        _ = mypkg.nonexistent_name  # type: ignore[attr-defined]
