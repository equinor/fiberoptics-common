import numpy as np
import pandas as pd
import pytest

from fiberoptics.common.scikit import MinMax2dScaler, Robust2dScaler, Standard2dScaler


@pytest.mark.parametrize(
    "scaler_cls,expected_values",
    [
        pytest.param(
            MinMax2dScaler,
            [[0.0, np.nan], [0.4, 0.6], [0.8, 1.0]],
            id="minmax",
        ),
        pytest.param(
            Robust2dScaler,
            [[-1.5, np.nan], [-0.5, 0.0], [0.5, 1.0]],
            id="robust",
        ),
        pytest.param(
            Standard2dScaler,
            (np.array([[1.0, np.nan], [3.0, 4.0], [5.0, 6.0]]) - 3.8) / np.sqrt(2.96),
            id="standard",
        ),
    ],
)
def test_2d_scalers_preserve_shape_nans_and_scaled_values(scaler_cls, expected_values):
    index = pd.date_range("2024-01-01", periods=3, freq="1s", tz="UTC")
    df = pd.DataFrame(
        [
            [1.0, np.nan],
            [3.0, 4.0],
            [5.0, 6.0],
        ],
        index=index,
        columns=["a", "b"],
    )

    scaler = scaler_cls()
    transformed = scaler.fit_transform(df)
    restored = scaler.inverse_transform(transformed)

    expected_transformed = pd.DataFrame(expected_values, index=index, columns=["a", "b"])
    pd.testing.assert_frame_equal(transformed, expected_transformed)
    pd.testing.assert_frame_equal(restored, df)


@pytest.mark.parametrize("scaler_cls", [MinMax2dScaler, Robust2dScaler, Standard2dScaler])
def test_2d_scalers_fit_and_transform_with_all_nan_row(scaler_cls):
    train_index = pd.date_range("2024-01-01", periods=3, freq="1s", tz="UTC")
    train_df = pd.DataFrame(
        [
            [1.0, 2.0],
            [np.nan, np.nan],
            [5.0, 6.0],
        ],
        index=train_index,
        columns=["a", "b"],
    )
    test_index = pd.date_range("2024-01-02", periods=2, freq="1s", tz="UTC")
    test_df = pd.DataFrame(
        [
            [np.nan, np.nan],
            [3.0, 4.0],
        ],
        index=test_index,
        columns=["a", "b"],
    )

    scaler = scaler_cls().fit(train_df)
    transformed = scaler.transform(test_df)
    restored = scaler.inverse_transform(transformed)

    assert transformed.shape == test_df.shape
    assert transformed.iloc[0].isna().all()
    pd.testing.assert_index_equal(transformed.index, test_df.index)
    pd.testing.assert_index_equal(transformed.columns, test_df.columns)
    pd.testing.assert_frame_equal(restored, test_df)
