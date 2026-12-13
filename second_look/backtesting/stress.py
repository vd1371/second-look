"""Historical stress windows over rough market episodes."""

from datetime import date

import pandas as pd

from .performance import period_metrics

# At least 20 named episodes; overlapping calendar coverage of major crises.
STRESS_WINDOWS: list[tuple[str, date, date]] = [
    ("1987 Black Monday", date(1987, 10, 1), date(1987, 10, 31)),
    ("1990 Gulf War / recession", date(1990, 7, 1), date(1990, 10, 31)),
    ("1994 bond market selloff", date(1994, 2, 1), date(1994, 5, 31)),
    ("1997 Asian financial crisis", date(1997, 7, 1), date(1997, 12, 31)),
    ("1998 LTCM / Russia default", date(1998, 7, 1), date(1998, 10, 31)),
    ("1999 equity melt-up peak", date(1999, 10, 1), date(2000, 3, 31)),
    ("2000-2001 dot-com collapse", date(2000, 3, 1), date(2001, 9, 30)),
    ("2001 September 11 shock", date(2001, 9, 1), date(2001, 10, 31)),
    ("2002 accounting / recession", date(2002, 6, 1), date(2002, 10, 31)),
    ("2007 quant equity liquidation", date(2007, 7, 1), date(2007, 8, 31)),
    ("2008 Lehman collapse", date(2008, 9, 1), date(2008, 10, 31)),
    ("2008 global financial crisis (full year)", date(2008, 1, 1), date(2008, 12, 31)),
    ("2009 recovery volatility", date(2009, 1, 1), date(2009, 6, 30)),
    ("2010 Flash Crash", date(2010, 5, 1), date(2010, 5, 31)),
    ("2011 US downgrade / EU debt", date(2011, 7, 1), date(2011, 10, 31)),
    ("2015 China devaluation / EM", date(2015, 6, 1), date(2015, 9, 30)),
    ("2015-16 oil & China slowdown", date(2015, 12, 1), date(2016, 2, 29)),
    ("2016 Brexit referendum", date(2016, 6, 1), date(2016, 6, 30)),
    ("2018 Q4 risk-off", date(2018, 10, 1), date(2018, 12, 31)),
    ("2020 COVID crash", date(2020, 2, 1), date(2020, 4, 30)),
    ("2020 COVID peak month", date(2020, 3, 1), date(2020, 3, 31)),
    ("2022 inflation / rate hikes", date(2022, 1, 1), date(2022, 10, 31)),
    ("2023 regional bank stress", date(2023, 3, 1), date(2023, 5, 31)),
    ("2024 August volatility spike", date(2024, 8, 1), date(2024, 8, 31)),
]

MIN_STRESS_DAYS = 5


def run_stress_tests(returns: pd.Series) -> list[dict]:
    if not isinstance(returns.index, pd.DatetimeIndex):
        return []

    results = []
    for name, start, end in STRESS_WINDOWS:
        start_ts = pd.Timestamp(start)
        end_ts = pd.Timestamp(end)
        slice_ = returns.loc[start_ts:end_ts]
        if len(slice_) < MIN_STRESS_DAYS:
            results.append(
                {
                    "name": name,
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "status": "insufficient_data",
                    "n_days": len(slice_),
                }
            )
            continue
        metrics = period_metrics(slice_)
        assert metrics is not None
        results.append(
            {
                "name": name,
                "start": start.isoformat(),
                "end": end.isoformat(),
                "status": "computed",
                **metrics,
            }
        )
    return results
