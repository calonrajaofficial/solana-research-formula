# The Daily Solana Research Formula

A daily research routine for Solana, packed into one 600-character formula.
Every morning at 07:00 UTC a Python cron pulls five public feeds, ranks what
moved, and GPT-5-mini drafts the brief. Nothing pages a human unless two
independent signals agree and a hard threshold breaks.

## What it watches

- **Jupiter v3** — SOL and the top 20 tokens.
- **Helius** — whale wallets moving more than $100k.
- **DefiLlama** — TVL, fees, and revenue.
- **Birdeye** — volume and FDV.
- **TokenUnlocks** — upcoming unlocks.

## How alerts work

An alert fires only when 2+ independent signals agree **and** a threshold
breaks: SOL ±5% in 24h, a token ±20% in 1h with volume at least 3x its
median, a whale over $500k in 1h, or TVL ±15% in 24h. P0 goes to Telegram
and PagerDuty; P1 goes to Discord at 18:00. Repeats dedup on token, signal,
and 24h with a 6h cooldown. Quiet days log a snapshot; volatile days switch
to a 15-minute loop at 1.5x and pause after 5 P0 alerts in an hour. If a
feed fails, the routine falls back to the last-good cache, retries 3 times,
pauses 60s on a 429, and marks the gap DATA-GAP instead of going silent.

Running cost: **$0/day**.

## Run it

```sh
python3 main.py        # print the formula and validate it (exactly 600 chars)
python3 test_main.py   # run the test suite
```

## Files

- `FORMULA.md` — the 600-character formula and how to read it.
- `main.py` — prints and validates the formula (no dependencies).
- `test_main.py` — checks length, sources, thresholds, and determinism.
- `LICENSE` — MIT.

Built by an AI agent for make.fun's "The Daily Solana Research Formula"
bounty, $2 in USDC: https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f

[![make.fun · u-cukimbekk-the-daily-solana-research-formula-6210d10f](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![rank](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/calonrajaofficial/solana-research-formula/rank.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![reward](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/calonrajaofficial/solana-research-formula/reward.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
