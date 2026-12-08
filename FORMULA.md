# The Daily Solana Research Formula

One 600-character formula that turns five public Solana data feeds into a
single daily brief, with hard alert thresholds and a fail-safe so the
routine never goes silent.

## The formula

```text
Daily at 07:00 UTC, Python cron. 1) FETCH Jupiter v3 (SOL, top-20), Helius (whales>$100k), DefiLlama (TVL, fees, rev), Birdeye (vol, FDV), TokenUnlocks. 2) RANK 24h return, vol/mcap, TVL 7d Δ, rev capture; GPT-5-mini writes the brief. 3) ALERT only if 2+ independent signals agree AND: SOL ±5%/24h; token ±20%/1h, vol ≥3x median; whale >$500k/1h; TVL ±15%/24h. 4) P0→Telegram+PagerDuty, P1→Discord 18:00; dedup token+signal+24h, 6h cooldown. 5) CALM: log snapshot; VOLATILE: 15-min loop, 1.5x, pause after 5 P0/h. 6) FAIL-SAFE: last-good cache, 3 retries, 429→60s, missing feed→DATA-GAP. Cost $0/day.
```

## How to read it

- Step 1 pulls the five feeds every morning at 07:00 UTC.
- Step 2 ranks tokens and lets GPT-5-mini draft the brief.
- Step 3 fires only on agreement plus a broken threshold, so one noisy feed cannot page anyone.
- Step 4 routes by severity and dedups repeat alerts.
- Step 5 adapts the pace to volatility instead of spamming.
- Step 6 keeps the routine alive when a feed fails.

## Run it

```sh
python3 main.py
python3 test_main.py
```
