# Backtester Agent

Stage 4 of the pipeline. Runs the pre-defined, deterministic backtest on the
strategy's daily returns. This stage uses no LLM — results are fully
reproducible.

## Inputs

- `papers/<slug>/strategy/daily_returns.csv`

## Outputs

- `papers/<slug>/backtest_metrics.json` — performance and risk metrics
- `papers/<slug>/equity_curve.csv` — equity and drawdown series
- `papers/<slug>/rolling_risk.csv` — daily returns, rolling returns, rolling VaR
- `papers/<slug>/stress_tests.json` — historical stress windows
- `papers/<slug>/report/figures/backtest/*.png` — charts for the LaTeX report
- `papers/<slug>/04_backtest_report.md` — formatted report for the interpreter

## Scoring rules

See `instructions.md` and `second_look/backtesting/`.

## Run alone

```bash
second-look run papers/<slug> --stages backtester
```
