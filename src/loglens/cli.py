"""Command-line interface for LogLens."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TextIO

from .core import analyze_lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="loglens",
        description="Search and summarize text log files.",
    )
    parser.add_argument("file", help="log file to read, or '-' for standard input")
    parser.add_argument("--level", choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                        help="show only lines with this exact severity")
    parser.add_argument("--contains", help="show lines containing this literal text")
    parser.add_argument("--regex", help="show lines matching this regular expression")
    parser.add_argument("--ignore-case", action="store_true", help="make text and regex searches case-insensitive")
    parser.add_argument("--count", action="store_true", help="print only the number of matching lines")
    parser.add_argument("--json", action="store_true", help="print matches and summary as JSON")
    return parser


def _read_lines(filename: str, stdin: TextIO) -> list[str]:
    if filename == "-":
        return stdin.readlines()
    return Path(filename).read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        lines = _read_lines(args.file, sys.stdin)
        result = analyze_lines(
            lines,
            level=args.level,
            contains=args.contains,
            regex=args.regex,
            ignore_case=args.ignore_case,
        )
    except (OSError, re.error, ValueError) as exc:  # pragma: no cover - exercised by CLI users
        print(f"loglens: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2))
    elif args.count:
        print(result["matched_lines"])
    else:
        for match in result["matches"]:
            print(f"{match['line']}: [{match['level']}] {match['text']}")
        print(f"Matched {result['matched_lines']} of {result['total_lines']} lines.")

    return 0


# re is imported here so malformed regexes are reported cleanly by main().
import re
