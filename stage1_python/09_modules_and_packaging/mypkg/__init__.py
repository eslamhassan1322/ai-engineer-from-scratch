"""mypkg: مثال صغير على package.

الـ __init__.py بيتنفذ أول ما حد يستورد mypkg، فبنستخدمه
لتعريف الـ public API في مكان واحد.
"""

from .mathops import add, mul

__all__ = ["add", "mul", "VERSION"]

VERSION = "0.1.0"
