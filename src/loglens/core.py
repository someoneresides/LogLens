"""Core log parsing and filtering, independent of the command-line interface."""

from __future__ import annotations

import re
from collections import Counter
from typing import Iterable

_LEVEL_PATTERN = re.compile(r"\b(DEBUG|INFO|WARN(?:ING)?|ERROR|CRITICAL|FATAL)\b", re.IGNORECASE)
_LEVEL_NORMALIZATION = {"WARN": "WARNING", "FATAL": "CRITICAL"}


def classify_level(line: str) -> str:
    """Return the first recognized severity in *line*, or ``UNKNOWN``."""
    match = _LEVEL_PATTERN.search(line)
    if not match:
        return "UNKNOWN"
    level = match.group(1).upper()
    return _LEVEL_NORMALIZATION.get(level, level)


def analyze_lines(
    lines: Iterable[str],
    *,
    level: str | None = None,
    contains: str | None = None,
    regex: str | None = None,
    ignore_case: bool = False,
) -> dict:
    """Filter lines and return matches plus summary counts.

    Line numbers are one-based. Multiple filters are combined with AND.
    """
    normalized_level = _LEVEL_NORMALIZATION.get(level.upper(), level.upper()) if level else None
    flags = re.IGNORECASE if ignore_case else 0
    pattern = re.compile(regex, flags) if regex else None
    matches = []
    level_counts: Counter[str] = Counter()
    total_lines = 0

    for line_number, raw_line in enumerate(lines, start=1):
        total_lines += 1
        line = raw_line.rstrip("\r\n")
        severity = classify_level(line)
        level_counts[severity] += 1

        if normalized_level and severity != normalized_level:
            continue
        if contains is not None:
            haystack = line.casefold() if ignore_case else line
            needle = contains.casefold() if ignore_case else contains
            if needle not in haystack:
                continue
        if pattern and not pattern.search(line):
            continue

        matches.append({"line": line_number, "level": severity, "text": line})

    return {
        "total_lines": total_lines,
        "matched_lines": len(matches),
        "level_counts": dict(sorted(level_counts.items())),
        "matches": matches,
    }
