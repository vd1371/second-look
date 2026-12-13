"""Classic return and drawdown statistics."""

import numpy as np
import pandas as pd

from .constants import TRADING_DAYS


def equity_and_drawdown(returns):
    equity = (1.0 + returns).cumprod()
    running_max = equity.cummax()
    drawdown = equity / running_max - 1.0
    return equity, drawdown


def market_equity_curve(
    strategy_index: pd.Index, market_returns: pd.Series
) -> pd.Series | None:
    """Growth of $1 for the benchmark on the strategy calendar (flat on missing market days)."""
    if not isinstance(strategy_index, pd.DatetimeIndex):
        return None
    aligned = market_returns.reindex(strategy_index)
    if not aligned.notna().any():
        return None
    equity = 1.0
    values: list[float] = []
    for r in aligned:
        if pd.notna(r):
            equity *= 1.0 + float(r)
        values.append(equity)
    return pd.Series(values, index=strategy_index)


def capm_beta(strategy: pd.Series, market: pd.Series) -> float:
    """OLS slope of strategy return on market return (rf = 0, matching Sharpe convention)."""
    aligned = pd.concat([strategy, market], axis=1, join="inner").dropna()
    if len(aligned) < 2:
        return float("nan")
    s = aligned.iloc[:, 0].to_numpy()
    m = aligned.iloc[:, 1].to_numpy()
    var_m = np.var(m, ddof=1)
    if var_m <= 0:
        return float("nan")
    cov_sm = np.cov(s, m, ddof=1)[0, 1]
    return float(cov_sm / var_m)


def performance_metrics(
    returns,
    equity,
    drawdown,
    has_dates: bool,
    market_returns=None,
):
    n_years = max(len(returns) / TRADING_DAYS, 1e-9)
    total_return = float(equity.iloc[-1] - 1.0)
    cagr = float(equity.iloc[-1] ** (1 / n_years) - 1.0)
    ann_vol = float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
    ann_return = float(returns.mean() * TRADING_DAYS)
    sharpe = float(ann_return / ann_vol) if ann_vol > 0 else float("nan")
    max_dd = float(drawdown.min())
    start = str(returns.index[0].date()) if has_dates else None
    end = str(returns.index[-1].date()) if has_dates else None
    out = {
        "start_date": start,
        "end_date": end,
        "n_days": len(returns),
        "total_return": round(total_return, 6),
        "cagr": round(cagr, 6),
        "annualized_volatility": round(ann_vol, 6),
        "annualized_mean_return": round(ann_return, 6),
        "sharpe_ratio": round(sharpe, 4),
        "max_drawdown": round(max_dd, 6),
    }
    if market_returns is not None:
        beta = capm_beta(returns, market_returns)
        out["beta"] = round(beta, 4) if not np.isnan(beta) else None
    return out


def period_metrics(returns_slice):
    if len(returns_slice) == 0:
        return None
    equity = (1.0 + returns_slice).cumprod()
    total_return = float(equity.iloc[-1] - 1.0)
    n_years = max(len(returns_slice) / TRADING_DAYS, 1e-9)
    return {
        "n_days": len(returns_slice),
        "total_return": round(total_return, 6),
        "cagr": round(float(equity.iloc[-1] ** (1 / n_years) - 1.0), 6),
    }
