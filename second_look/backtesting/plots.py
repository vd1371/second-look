"""Save backtest charts under the paper report directory for LaTeX inclusion."""

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from .constants import ROLLING_RETURN_WINDOW
from .performance import market_equity_curve


def _style_axes(ax, title: str, ylabel: str) -> None:
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def save_backtest_figures(
    returns: pd.Series,
    equity: pd.Series,
    drawdown: pd.Series,
    rolling_risk: pd.DataFrame,
    stress_results: list[dict],
    figures_dir: Path,
    *,
    market_returns: pd.Series | None = None,
) -> list[str]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    rel_paths: list[str] = []
    has_dates = isinstance(returns.index, pd.DatetimeIndex)
    x_equity = equity.index if has_dates else range(len(equity))

    # Equity curve (strategy vs market when available)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(
        x_equity,
        equity.values,
        color="#1f4e79",
        linewidth=1.2,
        label="Strategy",
    )
    if market_returns is not None and has_dates:
        mkt_equity = market_equity_curve(returns.index, market_returns)
        if mkt_equity is not None:
            ax.plot(
                x_equity,
                mkt_equity.values,
                color="#95a5a6",
                linewidth=1.0,
                linestyle="--",
                label="Market",
            )
            ax.legend(loc="upper left", fontsize=8)
    _style_axes(ax, "Cumulative equity (growth of $1)", "Equity")
    fig.autofmt_xdate()
    fig.tight_layout()
    rel = "figures/backtest/equity_curve.png"
    fig.savefig(figures_dir / "equity_curve.png", dpi=150)
    plt.close(fig)
    rel_paths.append(rel)

    # Drawdown
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.fill_between(x_equity, drawdown.values, 0, color="#c0392b", alpha=0.6)
    _style_axes(ax, "Drawdown", "Drawdown")
    fig.autofmt_xdate()
    fig.tight_layout()
    rel = "figures/backtest/drawdown.png"
    fig.savefig(figures_dir / "drawdown.png", dpi=150)
    plt.close(fig)
    rel_paths.append(rel)

    roll_col = f"rolling_{ROLLING_RETURN_WINDOW}d_return"
    if has_dates and roll_col in rolling_risk.columns:
        fig, ax = plt.subplots(figsize=(10, 3))
        ax.plot(
            rolling_risk.index,
            rolling_risk[roll_col].values,
            color="#27ae60",
            linewidth=1.0,
        )
        _style_axes(
            ax,
            f"{ROLLING_RETURN_WINDOW}-day rolling return",
            "Rolling return",
        )
        fig.autofmt_xdate()
        fig.tight_layout()
        rel = "figures/backtest/rolling_returns.png"
        fig.savefig(figures_dir / "rolling_returns.png", dpi=150)
        plt.close(fig)
        rel_paths.append(rel)

        fig, ax = plt.subplots(figsize=(10, 4))
        rets = rolling_risk["return"]
        var = rolling_risk["rolling_var_95"]
        breaches = rolling_risk["var_95_breach"].astype(bool)
        ax.plot(
            rolling_risk.index,
            rets,
            color="#7f8c8d",
            linewidth=0.8,
            label="Daily return",
        )
        ax.plot(
            rolling_risk.index,
            var,
            color="#e67e22",
            linewidth=1.0,
            label="Rolling VaR 95%",
        )
        ax.scatter(
            rolling_risk.index[breaches],
            rets[breaches],
            color="#c0392b",
            s=12,
            zorder=3,
            label="VaR 95% breach",
        )
        ax.axhline(0, color="black", linewidth=0.5, alpha=0.5)
        ax.legend(loc="upper right", fontsize=8)
        _style_axes(ax, "Daily returns vs rolling historical VaR (95%)", "Return")
        fig.autofmt_xdate()
        fig.tight_layout()
        rel = "figures/backtest/var_breaches.png"
        fig.savefig(figures_dir / "var_breaches.png", dpi=150)
        plt.close(fig)
        rel_paths.append(rel)

    computed = [s for s in stress_results if s.get("status") == "computed"]
    if computed:
        names = [s["name"] for s in computed]
        rets = [s["total_return"] for s in computed]
        height = max(6, len(computed) * 0.28)
        fig, ax = plt.subplots(figsize=(10, height))
        colors = ["#c0392b" if r < 0 else "#27ae60" for r in rets]
        ax.barh(names, rets, color=colors)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Total return over stress window")
        ax.set_title("Historical stress tests")
        ax.grid(True, axis="x", alpha=0.3)
        fig.tight_layout()
        rel = "figures/backtest/stress_tests.png"
        fig.savefig(figures_dir / "stress_tests.png", dpi=150)
        plt.close(fig)
        rel_paths.append(rel)

    return rel_paths
