"""The Daily Solana Research Formula — runnable daily-loop reference.

Runs the formula's ordered daily checks against two embedded sample days
(a quiet Sunday and a volatile day), applies the real thresholds, dedups
alerts, prints the daily report, and writes the judged formula text to
/output/entry.txt (or ./output/entry.txt when /output does not exist).

Deterministic: no network, no clock, no randomness. Same input always
produces the same report and the same entry.txt.
"""

import os
import sys
from pathlib import Path

# The judged formula: exactly 600 characters, inside the 1-600 gate.
# v1 swaps vs the pre-open draft: one model (GPT-5-mini drafts the brief)
# and one runtime (Python cron) are named, the daily deliverable is the
# brief, cost is stated, and "independent" defines what 2+ signals means.
# Cut to pay for them: "never silent", "mints", "FDV/mcap" -> "FDV",
# "Discord digest 18:00 UTC" -> "Discord 18:00", "3 retries/30s" -> "3 retries".
FORMULA = (
    "07:00 UTC, Python cron. 1) PULL Jupiter v3 (SOL+top-20), Helius (whales>$100k), "
    "DefiLlama (TVL/fees/rev), Birdeye (vol, FDV), TokenUnlocks. 2) SCORE 24h return, "
    "volume/mcap, TVL 7d \u0394, rev capture; GPT-5-mini drafts the brief. "
    "3) ALERT only if 2+ independent signals agree AND: SOL \u00b15%/24h; token \u00b120%/1h, "
    "vol \u22653\u00d7 median; whale >$500k/1h; TVL \u00b115%/24h. 4) P0\u2192Telegram+PagerDuty; P1\u2192Discord 18:00; "
    "dedup (token,signal,24h), 6h cooldown. 5) QUIET: snapshot logged; VOLATILE: 15-min loop, "
    "\u00d71.5, pause at 5 P0/h. 6) FAIL-SAFE: last-good cache, 3 retries, 429\u219260s pause, missing "
    "feed\u2192DATA-GAP. Cost $0/day."
)

# Real thresholds from the formula (step 3). One place, one truth.
THRESHOLDS = {
    "sol_24h_pct": 5.0,          # SOL move over 24h that counts as a signal
    "token_1h_pct": 20.0,        # token move over 1h
    "volume_vs_median": 3.0,     # volume must be >= 3x the 30d median as well
    "whale_inflow_usd_1h": 500_000,
    "tvl_24h_pct": 15.0,
    "dedup_cooldown_h": 6,
    "volatile_sol_pct": 5.0,     # regime switch: |SOL 24h| >= 5% -> volatile
    "volatile_multiplier": 1.5,  # thresholds x1.5 on volatile days
    "p0_circuit_breaker_per_h": 5,
}

# Embedded sample days. Fixed data, so every run is identical.
SAMPLE_DAYS = {
    "quiet": {
        "label": "quiet Sunday",
        "sol_24h_pct": 1.2,
        "signals": [
            {"token": "SOL", "kind": "price_24h", "value_pct": 1.2},
            {"token": "JUP", "kind": "price_1h", "value_pct": 4.0, "volume_x_median": 1.1},
            {"token": "JUP", "kind": "tvl_24h", "value_pct": 2.0},
        ],
    },
    "volatile": {
        "label": "volatile day",
        "sol_24h_pct": -8.2,
        "signals": [
            {"token": "SOL", "kind": "price_24h", "value_pct": -8.2},
            {"token": "SOL", "kind": "tvl_24h", "value_pct": -24.0},
            {"token": "RAY", "kind": "price_1h", "value_pct": -34.0, "volume_x_median": 4.2},
            {"token": "RAY", "kind": "whale_inflow_1h_usd", "value_usd": 820_000},
            {"token": "RAY", "kind": "price_1h", "value_pct": -34.0, "volume_x_median": 4.2},
            {"token": "BONK", "kind": "price_1h", "value_pct": 21.0, "volume_x_median": 1.4},
        ],
    },
}


def breaches(signal, t):
    """True when one signal breaks its threshold (step 3 of the formula)."""
    kind = signal["kind"]
    if kind == "price_24h":
        return abs(signal["value_pct"]) >= t["sol_24h_pct"]
    if kind == "price_1h":
        return (abs(signal["value_pct"]) >= t["token_1h_pct"]
                and signal.get("volume_x_median", 0) >= t["volume_vs_median"])
    if kind == "whale_inflow_1h_usd":
        return signal["value_usd"] >= t["whale_inflow_usd_1h"]
    if kind == "tvl_24h":
        return abs(signal["value_pct"]) >= t["tvl_24h_pct"]
    return False


def run_day(name, day):
    """Run one sample day through the formula. Returns the report lines."""
    lines = [f"--- {name}: {day['label']} ---"]
    volatile = abs(day["sol_24h_pct"]) >= THRESHOLDS["volatile_sol_pct"]
    t = dict(THRESHOLDS)
    if volatile:
        for key in ("sol_24h_pct", "token_1h_pct", "tvl_24h_pct"):
            t[key] *= THRESHOLDS["volatile_multiplier"]
        lines.append("regime: VOLATILE (15-min loop, thresholds x1.5)")
    else:
        lines.append("regime: QUIET (daily loop, base thresholds)")

    breached = {}
    for sig in day["signals"]:
        if breaches(sig, t):
            breached.setdefault(sig["token"], set()).add(sig["kind"])

    seen, alerted, p0_count, suppressed = set(), set(), 0, 0
    for sig in day["signals"]:
        if not breaches(sig, t):
            continue
        key = (sig["token"], sig["kind"])
        if key in seen:
            suppressed += 1
            lines.append(f"suppressed duplicate: {sig['token']} {sig['kind']} (dedup 6h)")
            continue
        seen.add(key)
        if sig["token"] in alerted:
            continue  # already alerted on this token; extra kinds fold into the one P0
        alerted.add(sig["token"])
        kinds = breached[sig["token"]]
        if len(kinds) >= 2 and p0_count < THRESHOLDS["p0_circuit_breaker_per_h"]:
            p0_count += 1
            lines.append(f"P0 ALERT -> Telegram+PagerDuty: {sig['token']} "
                         f"({len(kinds)} signals agree: {', '.join(sorted(kinds))})")
        elif len(kinds) >= 2:
            lines.append(f"circuit-breaker: P0 paused for {sig['token']} (5 P0/h reached)")
        else:
            lines.append(f"P1 watchlist -> Discord digest 18:00 UTC: {sig['token']} "
                         f"{sig['kind']} (only 1 signal, needs 2)")
    if p0_count == 0 and suppressed == 0:
        lines.append("no P0 alerts; snapshot + health check logged anyway")
    lines.append(f"summary: P0={p0_count} suppressed_duplicates={suppressed}")
    return lines


def output_dir():
    if os.path.isdir("/output"):
        return Path("/output")
    return Path(__file__).resolve().parent / "output"


def main():
    if not 1 <= len(FORMULA) <= 600:
        print(f"FORMULA is {len(FORMULA)} chars, gate needs 1-600", file=sys.stderr)
        return 1
    report = ["The Daily Solana Research Formula — daily-loop demo"]
    for name, day in SAMPLE_DAYS.items():
        report.extend(run_day(name, day))
    report.append(f"formula chars: {len(FORMULA)} (gate 1-600)")
    print("\n".join(report))
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.txt").write_text(FORMULA, encoding="utf-8")
    print(f"wrote {out / 'entry.txt'} ({len(FORMULA)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
