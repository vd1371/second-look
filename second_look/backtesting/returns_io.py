"""Load and normalize daily strategy and benchmark returns from CSV."""

from pathlib import Path

import pandas as pd

_DATE_NAMES = ("date", "timestamp", "day")
_RETURN_NAMES = ("return", "returns", "ret", "pnl")
_MARKET_COL_NAMES = (
    "market_return",
    "market",
    "mkt",
    "benchmark_return",
    "benchmark",
    "spy_return",
)
_MARKET_DATA_FILES = (
    "SPY.csv",
    "spy.csv",
    "idx_GSPC.csv",
    "^GSPC.csv",
    "GSPC.csv",
    "gspc.csv",
)


def _date_column(df: pd.DataFrame) -> str | None:
    return next((c for c in df.columns if c.lower() in _DATE_NAMES), None)


def _series_from_return_column(df: pd.DataFrame, ret_col: str) -> pd.Series:
    date_col = _date_column(df)
    if date_col is not None:
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col).set_index(date_col)
    numeric = pd.to_numeric(df[ret_col], errors="coerce")
    return numeric.dropna() if isinstance(numeric, pd.Series) else pd.Series(numeric).dropna()


def load_returns(returns_csv) -> pd.Series:
    df = pd.read_csv(returns_csv)
    ret_col = next((c for c in df.columns if c.lower() in _RETURN_NAMES), None)
    if ret_col is None:
        ret_col = df.columns[-1]
    return _series_from_return_column(df, ret_col)


def _market_column_in_returns(df: pd.DataFrame) -> str | None:
    for col in df.columns:
        if col.lower() in _MARKET_COL_NAMES:
            return col
    return None


def _close_to_close_returns(csv_path: Path) -> pd.Series:
    df = pd.read_csv(csv_path)
    date_col = _date_column(df)
    if date_col is None:
        raise ValueError(f"No date column in {csv_path.name}")
    close_col = next((c for c in df.columns if c.lower() == "close"), None)
    if close_col is None:
        raise ValueError(f"No close column in {csv_path.name}")
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)
    close = pd.to_numeric(df[close_col], errors="coerce")
    returns = close.pct_change()
    returns.index = pd.DatetimeIndex(df[date_col])
    return returns.dropna()


def load_market_returns(
    returns_csv, paper_dir: Path | None
) -> tuple[pd.Series | None, str | None]:
    """Benchmark daily returns for beta and equity-curve overlay.

    Prefers an explicit column in ``daily_returns.csv``, else the first matching
  file under ``data/`` (typically ``SPY.csv`` or a broad index CSV).
    """
    df = pd.read_csv(returns_csv)
    mkt_col = _market_column_in_returns(df)
    if mkt_col is not None:
        return _series_from_return_column(df, mkt_col), f"column:{mkt_col}"

    if paper_dir is None:
        return None, None
    data_dir = paper_dir / "data"
    if not data_dir.is_dir():
        return None, None
    for name in _MARKET_DATA_FILES:
        path = data_dir / name
        if path.is_file():
            try:
                return _close_to_close_returns(path), f"data/{name} (close-to-close)"
            except ValueError:
                continue
    return None, None
