import io
import pandas as pd
import pytest
from pandas.errors import OutOfBoundsDatetime

from app.core.data_loader import load_csv
from app.core.data_profiler import profile_dataframe
from app.core.execution_preparation import prepare_execution_dataframe
from app.utils.pandas_compat import to_datetime_ns


def test_dates_are_nanosecond_resolution():
    parsed = to_datetime_ns(pd.Series(["2023-12-07", None]), format="%Y-%m-%d")
    assert str(parsed.dtype) == "datetime64[ns]"
    assert parsed.isna().tolist() == [False, True]


def test_out_of_range_dates_raise_or_coerce():
    values = pd.Series(["9999-12-31", "2023-12-07"])
    with pytest.raises(OutOfBoundsDatetime):
        to_datetime_ns(values, format="%Y-%m-%d", errors="raise")
    coerced = to_datetime_ns(values, format="%Y-%m-%d", errors="coerce")
    assert str(coerced.dtype) == "datetime64[ns]"
    assert coerced.isna().tolist() == [True, False]


def test_sentinel_end_date_column_stays_text_end_to_end():
    content = b"name,end\nAnn,9999-12-31\nBob,2023-02-01\n"
    upload = io.BytesIO(content)
    upload.name = "dates.csv"
    upload.size = len(content)
    df = load_csv(upload)
    df = df[0] if isinstance(df, tuple) else df
    assert str(df["name"].dtype) == "object"
    profile = profile_dataframe(df)
    end = next(c for c in profile.columns if c.name == "end")
    assert end.inferred_type == "string"
    assert end.pandas_dtype == "object"
    assert str(prepare_execution_dataframe(df)["end"].dtype) == "object"
