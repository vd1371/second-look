"""Load and normalize daily strategy returns from CSV."""

import pandas as pd

_DATE_NAMES = ("date", "timestamp", "day")
_RETURN_NAMES = ("return", "returns", "ret", "pnl")


def load_returns(returns_csv) -> pd.Series:
    df = pd.read_csv(returns_csv)
    date_col = next((c for c in df.columns if c.lower() in _DATE_NAMES), None)
    ret_col = next((c for c in df.columns if c.lower() in _RETURN_NAMES), None)
    if ret_col is None:
        ret_col = df.columns[-1]
    if date_col is not None:
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col).set_index(date_col)
    numeric = pd.to_numeric(df[ret_col], errors="coerce")
    returns = (
        numeric.dropna()
        if isinstance(numeric, pd.Series)
        else pd.Series(numeric).dropna()
    )
    return returns
