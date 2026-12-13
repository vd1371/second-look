"""Value-at-risk, expected shortfall, and rolling exceedance counts."""

import numpy as np
import pandas as pd

from .constants import DEFAULT_VAR_WINDOW, ROLLING_RETURN_WINDOW


def _historical_var(returns: pd.Series, alpha: float) -> float:
    return float(np.quantile(returns.to_numpy(), alpha))


def _cvar(returns: pd.Series, var_level: float) -> float:
    tail = returns[returns <= var_level]
    if len(tail) == 0:
        return float(var_level)
    return float(tail.mean())


def full_sample_var_metrics(returns: pd.Series) -> dict:
    var_95 = _historical_var(returns, 0.05)
    var_99 = _historical_var(returns, 0.01)
    return {
        "var_95": round(var_95, 6),
        "cvar_95": round(_cvar(returns, var_95), 6),
        "var_99": round(var_99, 6),
        "cvar_99": round(_cvar(returns, var_99), 6),
        "var_method": "historical",
        "var_horizon_days": 1,
    }


def rolling_var_analysis(
    returns: pd.Series, window: int = DEFAULT_VAR_WINDOW
) -> tuple[pd.DataFrame, dict]:
    """Rolling historical VaR (95%) and count of days return falls below it."""
    min_periods = max(30, window // 4)
    rolling_var_95 = returns.rolling(window, min_periods=min_periods).quantile(0.05)
    valid = rolling_var_95.notna()
    breaches = (returns < rolling_var_95) & valid
    breach_count = int(breaches.sum())
    n_obs = int(valid.sum())
    breach_rate = float(breach_count / n_obs) if n_obs else float("nan")

    rolling_returns = returns.rolling(ROLLING_RETURN_WINDOW, min_periods=1).apply(
        lambda x: float(np.prod(1.0 + x) - 1.0),
        raw=True,
    )

    frame = pd.DataFrame(
        {
            "return": returns,
            f"rolling_{ROLLING_RETURN_WINDOW}d_return": rolling_returns,
            "rolling_var_95": rolling_var_95,
            "var_95_breach": breaches.astype(int),
        }
    )
    summary = {
        "rolling_var_window_days": window,
        "rolling_return_window_days": ROLLING_RETURN_WINDOW,
        "var_95_breach_count": breach_count,
        "var_95_breach_rate": round(breach_rate, 6),
        "rolling_var_observations": n_obs,
        "expected_breach_rate_at_95": 0.05,
    }
    return frame, summary
