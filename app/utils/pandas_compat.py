"""Keep pandas 3 behaving like pandas 2 where the app depends on it.

pandas 3 parses dates at microsecond resolution and therefore accepts dates
far outside the old nanosecond range (roughly 1677-09-21 to 2262-04-11), such
as the ``9999-12-31`` "no end date" sentinel. The app's conservative date
preparation relied on such values being rejected, and the reported column
dtypes (shown in the UI and sent to the planner) say ``datetime64[ns]``.
``to_datetime_ns`` pins results to nanoseconds so both stay unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

_NS_MIN = pd.Timestamp(np.iinfo(np.int64).min + 1, unit="ns")
_NS_MAX = pd.Timestamp(np.iinfo(np.int64).max, unit="ns")


def to_datetime_ns(values, *, errors: str = "raise", **kwargs):
    """``pd.to_datetime`` with results pinned to nanosecond resolution.

    With ``errors="raise"`` a value outside the nanosecond range raises
    ``pandas.errors.OutOfBoundsDatetime`` (a ``ValueError``), as pandas 2 did.
    With ``errors="coerce"`` such values become ``NaT``. Results that are not
    datetime64 (for example mixed time zones, which pandas returns as object)
    are passed through unchanged.
    """
    parsed = pd.to_datetime(values, errors=errors, **kwargs)
    if not isinstance(parsed, (pd.Series, pd.DatetimeIndex)):
        return parsed
    if not pd.api.types.is_datetime64_any_dtype(parsed.dtype):
        return parsed
    accessor = parsed.dt if isinstance(parsed, pd.Series) else parsed
    if errors == "coerce" and getattr(parsed.dtype, "tz", None) is None:
        in_range = parsed.isna() | ((parsed >= _NS_MIN) & (parsed <= _NS_MAX))
        if not bool(np.all(in_range)):
            parsed = parsed.where(in_range)
            accessor = parsed.dt if isinstance(parsed, pd.Series) else parsed
    return accessor.as_unit("ns")
