#!/usr/bin/env python3
"""Run the Daily Solana Research Formula: print it and validate it.

Reads FORMULA.md, extracts the formula from the first ```text fenced
block, checks it is exactly 600 characters, and prints the formula
followed by a one-line summary. No network, no dependencies.
"""

from __future__ import annotations

import sys
from pathlib import Path

FORMULA_PATH = Path(__file__).with_name("FORMULA.md")
EXPECTED_CHARS = 600
SOURCES = ("Jupiter v3", "Helius", "DefiLlama", "Birdeye", "TokenUnlocks")


def extract_formula(text: str) -> str:
    """Return the formula inside the first ```text fenced block."""
    lines = text.splitlines()
    inside = False
    collected: list[str] = []
    for line in lines:
        if line.strip() == "```text":
            inside = True
            continue
        if inside and line.strip() == "```":
            break
        if inside:
            collected.append(line)
    formula = "\n".join(collected).strip()
    if not formula:
        raise ValueError("no ```text fenced block found in FORMULA.md")
    return formula


def main() -> int:
    text = FORMULA_PATH.read_text(encoding="utf-8")
    formula = extract_formula(text)
    if len(formula) != EXPECTED_CHARS:
        print(
            f"formula is {len(formula)} chars, expected {EXPECTED_CHARS}",
            file=sys.stderr,
        )
        return 1
    missing = [s for s in SOURCES if s not in formula]
    if missing:
        print(f"missing sources: {', '.join(missing)}", file=sys.stderr)
        return 1
    print(formula)
    print(f"chars={len(formula)} sources={len(SOURCES)} cost=$0/day")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
