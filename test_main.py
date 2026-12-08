#!/usr/bin/env python3
"""Tests for the Daily Solana Research Formula entry. No network."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMULA_PATH = HERE / "FORMULA.md"
MAIN_PATH = HERE / "main.py"

SOURCES = ("Jupiter v3", "Helius", "DefiLlama", "Birdeye", "TokenUnlocks")
THRESHOLDS = ("±5%/24h", "±20%/1h", ">$500k/1h", "±15%/24h")


def read_formula() -> str:
    text = FORMULA_PATH.read_text(encoding="utf-8")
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
    return "\n".join(collected).strip()


class FormulaTests(unittest.TestCase):
    def test_exactly_600_chars(self):
        self.assertEqual(len(read_formula()), 600)

    def test_names_model_and_runtime(self):
        formula = read_formula()
        self.assertIn("GPT-5-mini", formula)
        self.assertIn("Python cron", formula)

    def test_all_five_sources_named(self):
        formula = read_formula()
        for source in SOURCES:
            self.assertIn(source, formula)

    def test_thresholds_present(self):
        formula = read_formula()
        for threshold in THRESHOLDS:
            self.assertIn(threshold, formula)

    def test_two_plus_signals_rule(self):
        self.assertIn("2+ independent signals", read_formula())

    def test_cost_zero(self):
        self.assertIn("$0/day", read_formula())


class MainTests(unittest.TestCase):
    def run_main(self):
        return subprocess.run(
            [sys.executable, str(MAIN_PATH)],
            capture_output=True,
            text=True,
            cwd=HERE,
            check=False,
        )

    def test_main_exits_zero(self):
        self.assertEqual(self.run_main().returncode, 0)

    def test_main_output_deterministic(self):
        first = self.run_main()
        second = self.run_main()
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stderr, second.stderr)

    def test_main_prints_summary(self):
        out = self.run_main().stdout
        self.assertIn("chars=600 sources=5", out)


if __name__ == "__main__":
    unittest.main()
