"""Stage 4: run the pre-defined backtest and write the results report."""

import json

import numpy as np

from ...backtesting.engine import run_backtest
from ..base import BaseAgent


def _fmt(x, pct=True):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{x:.2%}" if pct else f"{x:.2f}"


class BacktesterAgent(BaseAgent):
    name = "backtester"

    def run(self) -> str:
        metrics, stress_results = run_backtest(
            self.artifact("daily_returns"),
            self.artifact("backtest_metrics"),
            self.artifact("backtest_equity_curve"),
            self.artifact("backtest_figures_dir"),
            self.artifact("backtest_rolling_risk"),
            self.artifact("backtest_stress_tests"),
            paper_dir=self.paper_dir,
        )
        risk = metrics.get("risk", {})
        lines = [
            "# Backtest Report",
            "",
            f"Period: {metrics['start_date']} to {metrics['end_date']} "
            f"({metrics['n_days']} trading days)",
            "",
            "## Performance summary",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Total return | {_fmt(metrics['total_return'])} |",
            f"| CAGR | {_fmt(metrics['cagr'])} |",
            f"| Annualized volatility | {_fmt(metrics['annualized_volatility'])} |",
            f"| Annualized mean return | {_fmt(metrics['annualized_mean_return'])} |",
            f"| Sharpe ratio | {_fmt(metrics['sharpe_ratio'], pct=False)} |",
            f"| Max drawdown | {_fmt(metrics['max_drawdown'])} |",
        ]
        beta = metrics.get("beta")
        proxy = metrics.get("market_proxy")
        if beta is not None:
            lines.append(
                f"| Beta (vs market proxy) | {_fmt(beta, pct=False)} |"
            )
        if proxy:
            lines.append("")
            lines.append(
                f"Market proxy for beta and equity-curve overlay: `{proxy}`."
            )
        lines.extend(
            [
            "",
            "## Value at risk (historical, 1-day horizon)",
            "",
            "VaR and CVaR are computed from the full in-sample distribution of daily "
            "returns (CVaR = mean return on days at or below VaR).",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| VaR 95% | {_fmt(risk.get('var_95'))} |",
            f"| CVaR 95% | {_fmt(risk.get('cvar_95'))} |",
            f"| VaR 99% | {_fmt(risk.get('var_99'))} |",
            f"| CVaR 99% | {_fmt(risk.get('cvar_99'))} |",
            "",
            "## Rolling returns and VaR 95% exceedances",
            "",
            f"- Rolling return window: **{risk.get('rolling_return_window_days')}** "
            "trading days (saved in `rolling_risk.csv`).",
            f"- Rolling historical VaR 95% window: "
            f"**{risk.get('rolling_var_window_days')}** trading days.",
            f"- Days with return **below** rolling VaR 95%: "
            f"**{risk.get('var_95_breach_count')}** "
            f"out of **{risk.get('rolling_var_observations')}** "
            f"({_fmt(risk.get('var_95_breach_rate'))} realized; "
            "5% expected under a perfect 95% forecast).",
            "",
            "## Historical stress tests",
            "",
            f"Pre-defined crisis windows: **{metrics.get('stress_test_count')}** "
            f"({metrics.get('stress_tests_computed')} overlap the backtest "
            "sample with at least five trading days). Full detail in "
            "`stress_tests.json`.",
            "",
            "| Episode | Status | Days | Total return | CAGR (annualized) |",
            "|---|---|---:|---:|---:|",
            ]
        )
        for row in stress_results:
            if row.get("status") == "computed":
                lines.append(
                    f"| {row['name']} | computed | {row['n_days']} | "
                    f"{_fmt(row['total_return'])} | {_fmt(row['cagr'])} |"
                )
            else:
                lines.append(
                    f"| {row['name']} | insufficient data | {row.get('n_days', 0)} | "
                    "n/a | n/a |"
                )
        lines.extend(
            [
                "",
                "## Figures (for LaTeX report)",
                "",
                "Paths are relative to `report/report.tex`:",
                "",
            ]
        )
        for rel in metrics.get("report_figures", []):
            lines.append(f"- `{rel}`")
        lines.extend(
            [
                "",
                "## Method",
                "",
                "Analytics live under `second_look/backtesting/` "
                "(`engine.py` orchestrates performance, risk, stress, and plots). "
                "252 trading days per year. No transaction costs are added here; "
                "any costs belong in `strategy/strategy.py`.",
                "",
                "## Raw metrics JSON",
                "",
                f"```json\n{json.dumps(metrics, indent=2)}\n```",
                "",
                "## Claimed result (for comparison)",
                "",
                "_The interpreter agent should compare the metrics above against "
                "the result claimed in the paper._",
            ]
        )
        path = self.write_artifact("backtest_report", "\n".join(lines) + "\n")
        n_figs = len(metrics.get("report_figures", []))
        return (
            f"backtest report written to {path.name}; "
            f"{n_figs} figures under report/figures/backtest/"
        )
