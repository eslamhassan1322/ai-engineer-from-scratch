"""CLI صغيرة.

التشغيل: python -m mypkg.cli 2 3 --op mul
"""

from __future__ import annotations

import argparse

from .mathops import add, mul


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mypkg.cli", description="add or multiply two integers")
    parser.add_argument("a", type=int)
    parser.add_argument("b", type=int)
    parser.add_argument("--op", choices=("add", "mul"), default="add")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = add(args.a, args.b) if args.op == "add" else mul(args.a, args.b)
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
