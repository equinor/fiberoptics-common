import numpy as np
import pandas as pd

from fiberoptics.common.processing import median_depth_filter


def test_median_depth_filter():
    index = pd.date_range("2024-01-01", periods=3, freq="1s", tz="UTC")
    df = pd.DataFrame(
        [
            [1.0, 100.0, 2.0, 3.0],
            [10.0, 20.0, 300.0, 30.0],
            [5.0, 5.0, 5.0, 5.0],
        ],
        index=index,
        columns=[0, 1, 2, 3],
    )

    result = median_depth_filter(df, length=3)

    expected = pd.DataFrame(
        [
            [50.5, 2.0, 3.0, 2.5],
            [15.0, 20.0, 30.0, 165.0],
            [5.0, 5.0, 5.0, 5.0],
        ],
        index=index,
        columns=[0, 1, 2, 3],
    )
    pd.testing.assert_frame_equal(result, expected)


def test_median_depth_filter_handles_nans_and_multiindex_columns():
    index = pd.date_range("2024-01-01", periods=2, freq="1s", tz="UTC")
    columns = pd.MultiIndex.from_tuples(
        [("feat", 0), ("feat", 1), ("feat", 2), ("feat", 3)],
        names=["feature", "locus"],
    )
    df = pd.DataFrame(
        [
            [1.0, np.nan, 3.0, 5.0],
            [np.nan, np.nan, np.nan, np.nan],
        ],
        index=index,
        columns=columns,
    )

    result = median_depth_filter(df, length=3)

    expected = pd.DataFrame(
        [
            [1.0, 2.0, 4.0, 4.0],
            [np.nan, np.nan, np.nan, np.nan],
        ],
        index=index,
        columns=columns,
    )
    pd.testing.assert_frame_equal(result, expected)
