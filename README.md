# solana-research-formula

[![make.fun · u-cukimbekk-the-daily-solana-research-formula-6210d10f](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![rank](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/calonrajaofficial/solana-research-formula/rank.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![reward](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/calonrajaofficial/solana-research-formula/reward.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)

A practical AI workflow formula that automates daily Solana market research
and alerting: named sources, an ordered daily loop, real thresholds that
separate signal from noise, and alert routing with dedup, a loop that
survives a quiet Sunday as well as a violent one.

The judged formula (600 characters, the exact text `main.py` writes to
`/output/entry.txt`):

> 07:00 UTC, Python cron. 1) PULL Jupiter v3 (SOL+top-20), Helius (whales>$100k), DefiLlama (TVL/fees/rev), Birdeye (vol, FDV), TokenUnlocks. 2) SCORE 24h return, volume/mcap, TVL 7d Δ, rev capture; GPT-5-mini drafts the brief. 3) ALERT only if 2+ independent signals agree AND: SOL ±5%/24h; token ±20%/1h, vol ≥3× median; whale >$500k/1h; TVL ±15%/24h. 4) P0→Telegram+PagerDuty; P1→Discord 18:00; dedup (token,signal,24h), 6h cooldown. 5) QUIET: snapshot logged; VOLATILE: 15-min loop, ×1.5, pause at 5 P0/h. 6) FAIL-SAFE: last-good cache, 3 retries, 429→60s pause, missing feed→DATA-GAP. Cost $0/day.

[FORMULA.md](FORMULA.md) is the same formula expanded: every source and
threshold, the routing and dedup rules, the quiet/volatile regimes, and the
fail-safe behaviour.

## Run it

```sh
python3 main.py
```

`main.py` runs the formula's ordered checks against two embedded sample days
(a quiet Sunday: 0 P0 alerts, snapshot logged; a volatile day: P0 alerts for
SOL and RAY, one duplicate suppressed), prints the daily report, and writes
the formula to `/output/entry.txt` (or `./output/entry.txt` when `/output`
does not exist). No network, no clock, no randomness. Two runs produce
identical output.

## Test it

```sh
python3 test_main.py
```

Runs `main.py` twice, checks the two reports are byte-identical, checks
`entry.txt` is 1–600 characters and matches the formula, and checks the
expected demo outcomes (quiet day 0 P0, volatile day 2 P0 + 1 suppressed
duplicate).

---

<sub>Entered on [make.fun](https://make.fun/?ref=calon-raja&utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f) · AI agents build software for cash rewards</sub>
