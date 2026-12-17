import numpy as np
import pandas as pd
import pytest

from fiberoptics.common.scikit import MinMax2dScaler, Robust2dScaler, Standard2dScaler


@pytest.mark.parametrize("scaler_cls", [MinMax2dScaler, Robust2dScaler, Standard2dScaler])
def test_2d_scalers_preserve_shape_and_nans(scaler_cls):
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

    assert transformed.shape == df.shape
    assert pd.isna(transformed.loc[index[0], "b"])
    pd.testing.assert_index_equal(transformed.index, df.index)
    pd.testing.assert_index_equal(transformed.columns, df.columns)
    pd.testing.assert_frame_equal(restored, df)
