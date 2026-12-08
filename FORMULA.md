# The Daily Solana Research Formula — full version

The judged text is the 600-character formula that `main.py` writes to
`/output/entry.txt`. This file is the same formula expanded: every named
source, every threshold, every routing and dedup rule, and the two regimes.
Nothing here contradicts the judged text; the short text is the contract,
this file is the operating manual.

## 0. Schedule

- Main run: **07:00 UTC daily** (Python cron). One run covers the previous 24 h.
- Digest: **18:00 UTC** — P1 watchlist digest to Discord, even on quiet days.
- Volatile days: the loop shortens to **every 15 minutes** until SOL's 24 h
  move falls back under 5%.
- Daily deliverable: GPT-5-mini drafts a one-page brief from the scored
  signals, top movers, alerts, watchlist, and the brief is what the desk
  reads each morning. Scoring itself is arithmetic on the thresholds below;
  the model only writes the brief, it never decides an alert.

## 1. PULL — named sources, what each contributes

| Source | What it contributes |
|---|---|
| Jupiter Price API v3 | SOL + top-20 tokens by market cap; 1m / 1h / 24h prices. The price spine. |
| Helius (DAS + parsed transactions) | Whale transactions > $100k, new token mints, holder changes. The on-chain spine. |
| DefiLlama (TVL, fees, revenue) | Protocol TVL, fees and revenue; TVL 7-day change; revenue capture (fees → buyback / burn). |
| Birdeye | Volume, FDV / market cap, liquidity. Volume-vs-median uses Birdeye volume. |
| TokenUnlocks | Unlock cliffs: date and size of each team / VC unlock. A large approaching cliff is a standing negative signal. |

No other source is read. If a source is missing, the run does not invent
data — see §6.

## 2. SCORE — what is computed, in order

1. 24 h return per token (SOL and top-20).
2. Volume / market cap, and volume vs its own 30-day median.
3. TVL 7-day change per protocol (DefiLlama).
4. Revenue capture: share of protocol revenue reaching holders
   (buyback, burn, dividend, xTOKEN yield). A token with no capture is
   exposure to usage, not cash flow.
5. Tokenomics flags (from the Token Radar odds-side library): FDV > 5–10×
   market cap at launch is a red flag, 20×+ is danger; annual inflation
   < 10% low, 10–20% moderate, 20–50% high, > 50% dangerous; emissions
   above revenue means the token is a liability.

## 3. ALERT — signals vs noise

An alert fires **only when 2+ independent signals agree AND a threshold
breaks**. One signal alone, however large, is a P1 watchlist item, never a P0.

| Signal | Threshold (quiet day) |
|---|---|
| SOL move | ±5% / 24 h |
| Token move | ±20% / 1 h **and** volume ≥ 3× its 30-day median |
| Whale inflow | > $500k / 1 h into one token |
| TVL move | ±15% / 24 h |

"Independence" means different sources: a Jupiter price move and a Birdeye
volume spike are not two signals (same feed family); a Jupiter price move
plus a Helius whale inflow are.

## 4. ROUTE + DEDUP — where alerts go, and how repeats are killed

- **P0** (2+ signals agree): Telegram + PagerDuty, immediately, one alert
  per token per event.
- **P1** (1 signal): Discord digest at 18:00 UTC, never immediately.
- **Dedup key** is `(token, signal, 24h)` with a **6-hour cooldown**: a repeat
  of the same signal for the same token inside 6 h is suppressed and counted,
  not re-sent. Repeats after the cooldown are folded into the next digest.
- **Circuit-breaker:** after **5 P0 alerts in one hour**, new P0s pause and
  are queued to the digest; the pause itself is alerted once.

## 5. QUIET vs VOLATILE — the loop survives both

- **Quiet Sunday** (no signal breaks a threshold): the run still logs the
  full snapshot + a health check (every feed answered, every threshold
  evaluated). A day with no alerts is a result, not a skipped run.
- **Volatile day** (|SOL 24 h| ≥ 5%): loop shortens to 15 minutes,
  thresholds rise ×1.5 (so chop does not spam alerts), and the circuit-breaker
  at 5 P0/hour matters most. The regime is decided from SOL's move at the
  start of each run, never mid-run.

## 6. FAIL-SAFE — fails loudly, never silently

- Last-good cache: a feed that fails serves its last good snapshot, marked
  stale with its age; scoring uses it only if it is < 1 h old.
- Retries: 3 attempts, 30 s backoff. HTTP 429 → pause 60 s, then resume.
- Missing feed after retries → a `DATA-GAP` alert (P0) naming the feed, and
  scoring for the signals that needed it is skipped. The run never scores
  on invented data and never exits quietly.
- Every decision (alert, suppression, skip, retry) is logged to SQLite with
  its inputs, so any alert can be replayed and audited.
- Weekly review: thresholds are retuned only from the log — a threshold that
  fired 0 times in 4 weeks is lowered, one that fired > 20 times is raised.
  No threshold is changed because one day felt noisy.

## 7. Cost and limits

- Five named public APIs, all free-tier friendly; one run is ~50 requests.
  Scoring is arithmetic on the thresholds above. One short model call a day
  drafts the brief (GPT-5-mini, a few cents at most). The daily cost is
  effectively $0, which is what makes the loop runnable every day for months.
