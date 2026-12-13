"""Classic return and drawdown statistics."""

import numpy as np

from .constants import TRADING_DAYS


def equity_and_drawdown(returns):
    equity = (1.0 + returns).cumprod()
    running_max = equity.cummax()
    drawdown = equity / running_max - 1.0
    return equity, drawdown


def performance_metrics(returns, equity, drawdown, has_dates: bool):
    n_years = max(len(returns) / TRADING_DAYS, 1e-9)
    total_return = float(equity.iloc[-1] - 1.0)
    cagr = float(equity.iloc[-1] ** (1 / n_years) - 1.0)
    ann_vol = float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
    ann_return = float(returns.mean() * TRADING_DAYS)
    sharpe = float(ann_return / ann_vol) if ann_vol > 0 else float("nan")
    max_dd = float(drawdown.min())
    start = str(returns.index[0].date()) if has_dates else None
    end = str(returns.index[-1].date()) if has_dates else None
    return {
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


def period_metrics(returns_slice):
    if len(returns_slice) == 0:
        return None
    equity = (1.0 + returns_slice).cumprod()
    total_return = float(equity.iloc[-1] - 1.0)
    n_years = max(len(returns_slice) / TRADING_DAYS, 1e-9)
    ann_vol = float(returns_slice.std(ddof=1) * np.sqrt(TRADING_DAYS))
    running_max = equity.cummax()
    max_dd = float((equity / running_max - 1.0).min())
    return {
        "n_days": len(returns_slice),
        "total_return": round(total_return, 6),
        "annualized_volatility": round(ann_vol, 6),
        "max_drawdown": round(max_dd, 6),
        "cagr": round(float(equity.iloc[-1] ** (1 / n_years) - 1.0), 6),
    }
