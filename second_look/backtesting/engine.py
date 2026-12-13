"""Orchestrate load → metrics → stress → plots for the backtester agent.

Deliberately deterministic: no lookahead overlays at this layer. Strategy
returns are scored on a fixed, comparable footing across papers.
"""

import json
from pathlib import Path

import pandas as pd

from .performance import equity_and_drawdown, performance_metrics
from .plots import save_backtest_figures
from .returns_io import load_market_returns, load_returns
from .risk import full_sample_var_metrics, rolling_var_analysis
from .stress import run_stress_tests


def run_backtest(
    returns_csv,
    metrics_json,
    equity_csv,
    figures_dir: Path,
    rolling_risk_csv,
    stress_json,
    paper_dir: Path | None = None,
):
    returns = load_returns(returns_csv)
    has_dates = isinstance(returns.index, pd.DatetimeIndex)
    market_returns, market_source = load_market_returns(returns_csv, paper_dir)

    equity, drawdown = equity_and_drawdown(returns)
    metrics = performance_metrics(
        returns, equity, drawdown, has_dates, market_returns
    )
    if market_source:
        metrics["market_proxy"] = market_source
    var_metrics = full_sample_var_metrics(returns)
    rolling_frame, rolling_summary = rolling_var_analysis(returns)
    stress_results = run_stress_tests(returns)

    metrics["risk"] = {**var_metrics, **rolling_summary}
    metrics["stress_test_count"] = len(stress_results)
    metrics["stress_tests_computed"] = sum(
        1 for s in stress_results if s.get("status") == "computed"
    )

    figure_paths = save_backtest_figures(
        returns,
        equity,
        drawdown,
        rolling_frame,
        stress_results,
        figures_dir,
        market_returns=market_returns,
    )
    metrics["report_figures"] = figure_paths

    equity_frame = equity.to_frame("equity")
    equity_frame["drawdown"] = drawdown
    equity_frame.to_csv(equity_csv)
    rolling_frame.to_csv(rolling_risk_csv)

    with open(stress_json, "w", encoding="utf-8") as f:
        json.dump(stress_results, f, indent=2)

    with open(metrics_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    return metrics, stress_results
