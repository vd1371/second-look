# Backtester Agent — Scoring Specification

## Purpose of this document

The **backtester is not an LLM agent**. Stage 4 runs deterministic Python in
`second_look/backtesting/` against `strategy/daily_returns.csv`. This file is the
**versioned contract** for how every paper in the platform is scored.

If you change definitions here or in `backtesting/*.py`, **all historical and future
replication reports change meaning**. When you change scoring rules:

1. Update this document with rationale and effective date.
2. Bump or note a version in commit messages.
3. Expect interpreter and writer outputs to drift from older runs.

Human operators and downstream agents should treat `04_backtest_report.md` and
`backtest_metrics.json` as authoritative for performance numbers.

---

## Inputs

| Input | Path | Requirements |
|-------|------|----------------|
| Daily strategy returns | `strategy/daily_returns.csv` | Columns `date` (parseable dates), `return` (decimal daily return). Optional `market_return` / `benchmark` column for beta and chart overlay. Produced by strategy agent; may already embed transaction costs. |
| Market proxy (optional) | `data/SPY.csv` (etc.) | If no market column in returns CSV, close-to-close returns from the first matching file in `data/` (see `returns_io.py`). Used for `beta` and equity-curve market line only. |

The backtester does not read the paper, fundamentals, or positions beyond these paths.

---

## Outputs

| Artifact | Path | Description |
|----------|------|-------------|
| Metrics JSON | `backtest_metrics.json` | Full numeric summary + figure relative paths |
| Equity curve | `equity_curve.csv` | Cumulative equity and drawdown series |
| Rolling risk | `rolling_risk.csv` | Daily return, rolling 21d return, rolling VaR 95%, breach flag |
| Stress results | `stress_tests.json` | Per-episode metrics or insufficient_data |
| Figures | `report/figures/backtest/*.png` | Charts for LaTeX |
| Markdown report | `04_backtest_report.md` | Human-readable report for interpreter/writer |

---

## Global conventions

- **Trading year**: `TRADING_DAYS = 252` for annualization.
- **Equity**: Start at 1.0; compound daily: `equity_t = equity_{t-1} * (1 + r_t)`.
- **Drawdown**: `equity / cummax(equity) - 1`.
- **No overlays**: No position limits, leverage changes, risk parity adjustments, or
  benchmark hedging at this layer.
- **No added costs**: Transaction costs must be applied in `strategy.py` if desired;
  this layer does not deduct fees from returns again.
- **Sharpe ratio**: `annualized_mean_return / annualized_volatility` with sample std
  (`ddof=1`); **risk-free rate = 0** unless code is explicitly changed platform-wide.

---

## Performance metrics (full sample)

Computed on the entire return series with a valid datetime index when dates are present:

| Metric | Definition |
|--------|------------|
| `n_days` | Count of daily returns |
| `start_date`, `end_date` | First and last index dates |
| `total_return` | `equity[-1] - 1` |
| `cagr` | `equity[-1]^(1 / (n_days/252)) - 1` |
| `annualized_volatility` | `std(returns, ddof=1) * sqrt(252)` |
| `annualized_mean_return` | `mean(returns) * 252` |
| `sharpe_ratio` | `annualized_mean_return / annualized_volatility` (NaN if vol = 0) |
| `max_drawdown` | Minimum of drawdown series |
| `beta` | CAPM beta vs a **market proxy** when one is available: OLS slope of strategy daily return on market daily return (rf = 0, same as Sharpe). Omitted if no proxy. |
| `market_proxy` | Source of market returns: optional column on `daily_returns.csv`, else first match under `data/` (`SPY.csv`, `idx_GSPC.csv`, etc.) using close-to-close returns. |

Subperiod metrics for stress windows use `period_metrics` on slices (total return, CAGR,
`n_days` only — not max drawdown or ann. vol in the stress table).

---

## Risk metrics (full sample)

**Historical simulation**, 1-day horizon, on all daily returns:

| Metric | Definition |
|--------|------------|
| `var_95` | 5th percentile of daily returns |
| `cvar_95` | Mean return on days with return ≤ `var_95` |
| `var_99` | 1st percentile |
| `cvar_99` | Mean return on days with return ≤ `var_99` |

VaR is reported as a **return** (typically negative for long-only risk); CVaR is the
tail average (expected shortfall).

---

## Rolling analysis

Constants (`second_look/backtesting/constants.py`):

- `ROLLING_RETURN_WINDOW = 21` trading days — rolling compounded return over window.
- `DEFAULT_VAR_WINDOW = 252` trading days — rolling historical VaR at 5%.

For each day with enough history (`min_periods = max(30, window//4)` for VaR):

- Compute rolling 252d (default) 5% quantile of returns → `rolling_var_95`.
- **Breach**: day where `return < rolling_var_95` (strict inequality).
- Summarize: `var_95_breach_count`, `rolling_var_observations`, `var_95_breach_rate`.

Under a perfect 95% one-day VaR forecast, breach rate should be near **5%**; large
deviations are a diagnostic only, not a pass/fail gate.

Output saved to `rolling_risk.csv` for plots and optional writer discussion.

---

## Historical stress tests

Defined in `second_look/backtesting/stress.py` as `STRESS_WINDOWS`: **at least 20**
named calendar episodes (e.g. 2008 Lehman, 2020 COVID, 2022 rate hikes). For each
window `[start, end]`:

- Slice returns on the datetime index.
- If fewer than `MIN_STRESS_DAYS` (5) observations: status `insufficient_data`.
- Else: status `computed` with `total_return`, `cagr`, and `n_days` for that slice.

The backtest report Markdown table lists all episodes; full JSON in `stress_tests.json`.

**Important**: Short replication samples may cover only recent episodes — many rows will
show `insufficient data`. That is expected, not a failure.

---

## Figures

Generated under `report/figures/backtest/` for inclusion in LaTeX (paths listed in
`backtest_metrics.json` → `report_figures`, repeated in `04_backtest_report.md`).
Typical set includes equity/drawdown (strategy vs market when a proxy exists), rolling
risk visualizations, stress bar chart, and VaR breach chart (see `plots.py`).

Writer agent instructions require using these paths relative to `report/report.tex`.

---

## What the backtester does not do

- No walk-forward optimization, no factor regressions, no Fama-French attribution.
- No comparison to paper benchmarks unless encoded in the return series.
- No statistical significance tests (t-stats, bootstrap) unless added in a future version
  with a version bump here.
- No ML — purely rule-based analytics on the supplied return series.

---

## Downstream use

- **Interpreter** compares metrics to paper claims in `01_summary.md` and discusses stress
  and risk sections.
- **Writer** copies tables and embeds figures; must not alter definitions silently.

---

## Version history

| Version | Date | Notes |
|---------|------|-------|
| 1.0 | (initial) | 252d year; historical VaR/CVaR 95/99; 21d rolling return; 252d rolling VaR; predefined stress windows in `stress.py`. |
| 1.1 | 2026-12-13 | CAPM beta + market equity overlay; stress slices report total return/CAGR only; writer template adds VaR and stress sections. |

When you amend analytics, add a row above and describe breaking changes.