# Data agent

Stage 3 of the pipeline: turns the feasibility report's **Data acquisition
plan** into real files. The report's final `data_source:` marker selects the
mode:

- `data_source: yahoo` — generate and run a script that downloads the tickers
  and date range from Yahoo Finance (`yfinance`, adjusted daily OHLCV).
- `data_source: french` — generate and run a script that downloads the named
  Kenneth French Data Library files (e.g. `10_Portfolios_Prior_12_2` daily
  deciles and `F-F_Research_Data_Factors` monthly factors) and parses them
  into `data/french_deciles_daily.csv` and `data/ff_factors_monthly.csv`.

## What it does

1. Asks the LLM to write `strategy/fetch_data.py`, a self-contained script
   that downloads the data named in the feasibility report (Yahoo Finance or
   the French Data Library, depending on the marker).
2. Executes the script: `python fetch_data.py <paper>/data`.
3. Validates that every CSV it produced has a `date` column.

## Inputs

- `01_summary.md` (from the reader)
- `02_feasibility.md` (from the feasibility agent) — must contain the
  `## Data acquisition plan` section; if feasibility concluded the paper needs
  `data_source: alternative`, the orchestrator stops before this stage.

## Outputs

- `strategy/fetch_data.py`
- `data/*.csv` — per-ticker OHLCV files (`date, open, high, low, close,
  volume`) in yahoo mode, or the parsed French library files in french mode.

## Rerun behavior

Checkpointed like every stage: skipped if the fetch script and downloaded CSVs
still match their recorded hashes. Delete `data/*.csv` (or the stage's
checkpoint) to force a re-download; use `--force` to regenerate the script too.
