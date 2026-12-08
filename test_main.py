"""Tests for main.py: determinism, the 1-600 char gate, demo outcomes."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run():
    r = subprocess.run([sys.executable, "main.py"], cwd=HERE,
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, f"main.py failed: {r.stderr}"
    return r.stdout


def main():
    out1, out2 = run(), run()
    assert out1 == out2, "two runs differ: not deterministic"
    assert "--- quiet: quiet Sunday ---" in out1
    assert "summary: P0=0 suppressed_duplicates=0" in out1
    assert "P0 ALERT -> Telegram+PagerDuty: SOL" in out1
    assert "P0 ALERT -> Telegram+PagerDuty: RAY" in out1
    assert "suppressed duplicate: RAY price_1h (dedup 6h)" in out1
    assert "summary: P0=2 suppressed_duplicates=1" in out1
    assert "P0 ALERT -> Telegram+PagerDuty: BONK" not in out1  # 1 signal only
    entry_path = Path("/output/entry.txt")
    if not entry_path.exists():
        entry_path = HERE / "output" / "entry.txt"
    entry = entry_path.read_text(encoding="utf-8")
    assert 1 <= len(entry) <= 600, f"entry.txt is {len(entry)} chars"
    assert entry.strip(), "entry.txt is only whitespace"
    # Named sources the judge weighs (criterion 2).
    assert "Jupiter v3" in entry and "Helius" in entry
    assert "DefiLlama" in entry and "Birdeye" in entry and "TokenUnlocks" in entry
    # v1 swaps: one model + one runtime, the daily deliverable, cost,
    # and signal independence spelled out.
    assert "GPT-5-mini" in entry and "Python cron" in entry
    assert "drafts the brief" in entry and "Cost $0/day" in entry
    assert "independent signals" in entry
    assert "DATA-GAP" in entry and "6h cooldown" in entry
    print(f"all tests pass (entry.txt: {len(entry)} chars, deterministic)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
