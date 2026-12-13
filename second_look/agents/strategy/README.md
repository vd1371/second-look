# Strategy Agent

Stage 3 of the pipeline. Has Claude write `strategy.py` from the summary and
feasibility report, then executes it against `data/` to produce daily returns.

## Inputs

- `papers/<slug>/01_summary.md`
- `papers/<slug>/02_feasibility.md`
- `papers/<slug>/data/*.csv` (you provide; each needs a `date` column)

## Outputs

- `papers/<slug>/strategy/strategy.py` — the generated script
- `papers/<slug>/strategy/daily_returns.csv` — produced by running it

## Run alone

```bash
second-look run papers/<slug> --stages strategy
```
