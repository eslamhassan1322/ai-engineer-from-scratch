"""أدوات بتوضح إزاي الـ import system بيشتغل فعلاً."""

from __future__ import annotations

import importlib
import sys
from types import ModuleType


def dynamic_import(name: str) -> ModuleType:
    """import بالاسم كـ string. نفس اللي importlib.import_module بتعمله."""
    return importlib.import_module(name)


def module_identity(name: str) -> tuple[bool, bool]:
    """بترجع (نفس الـ object؟, موجود في sys.modules؟).

    الاستيراد التاني مش بيعيد تنفيذ الملف، بيرجع نفس الـ object من الكاش.
    """
    first = importlib.import_module(name)
    second = importlib.import_module(name)
    return first is second, sys.modules.get(name) is first


def public_names(name: str) -> list[str]:
    """الأسماء اللي الـ package بتعلنها في __all__."""
    module = importlib.import_module(name)
    return list(getattr(module, "__all__", []))


def module_file(name: str) -> str:
    module = importlib.import_module(name)
    return getattr(module, "__file__", "") or ""
