import h5py
import numpy as np
import pandas as pd
import pytest

from fiberoptics.common.io import read_hdf, write_hdf


@pytest.mark.parametrize("unit", ["us", "ns"])
def test_hdf_roundtrip_preserves_timestamps_and_nanosecond_storage(tmp_path, unit):
    filepath = str(tmp_path / f"sample_{unit}.h5")
    index = pd.date_range("2024-01-01", periods=5, freq="1s", tz="UTC").as_unit(unit)
    df = pd.DataFrame(
        np.arange(15, dtype=float).reshape(5, 3),
        index=index,
        columns=[0, 1, 2],
    )
    metadata = {"source": "synthetic", "version": 1}

    write_hdf(filepath, df, metadata)

    with h5py.File(filepath, mode="r") as file:
        stored_index = file["index"][:]
    np.testing.assert_array_equal(stored_index, index.as_unit("ns").asi8)

    loaded_df, loaded_metadata = read_hdf(filepath)

    assert loaded_metadata == metadata
    assert loaded_df.index.dtype == pd.DatetimeTZDtype(unit="ns", tz="UTC")
    assert list(loaded_df.index) == list(index)
    np.testing.assert_array_equal(loaded_df.values, df.values)
    assert list(loaded_df.columns) == list(df.columns)


def test_write_hdf_non_datetime_index(tmp_path):
    filepath = str(tmp_path / "sample_int_index.h5")
    index = pd.Index([10, 20, 30])
    df = pd.DataFrame(
        np.arange(6, dtype=float).reshape(3, 2),
        index=index,
        columns=[0, 1],
    )
    metadata = {"source": "synthetic"}

    write_hdf(filepath, df, metadata)

    with h5py.File(filepath, mode="r") as file:
        np.testing.assert_array_equal(file["index"][:], np.array([10, 20, 30]))
        np.testing.assert_array_equal(file["values"][:], df.values)
        np.testing.assert_array_equal(file["columns"][:], np.array([0, 1]))
        assert dict(file.attrs) == metadata
