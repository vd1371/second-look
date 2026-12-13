# Data agent

Stage 3 of the pipeline: turns the feasibility report's **Yahoo Finance data
plan** into real files.

## What it does

1. Asks the LLM to write `strategy/fetch_data.py`, a self-contained script that
   downloads the tickers and date range named in the feasibility report from
   Yahoo Finance (`yfinance`, adjusted daily OHLCV).
2. Executes the script: `python fetch_data.py <paper>/data`.
3. Validates that every CSV it produced has a `date` column.

## Inputs

- `01_summary.md` (from the reader)
- `02_feasibility.md` (from the feasibility agent) — must contain the
  `## Yahoo Finance data plan` section; if feasibility concluded the paper needs
  `data_source: alternative`, the orchestrator stops before this stage.

## Outputs

- `strategy/fetch_data.py`
- `data/*.csv` — one per ticker with columns
  `date, open, high, low, close, volume`

## Rerun behavior

Checkpointed like every stage: skipped if the fetch script and downloaded CSVs
still match their recorded hashes. Delete `data/*.csv` (or the stage's
checkpoint) to force a re-download; use `--force` to regenerate the script too.
