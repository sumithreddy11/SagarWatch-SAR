"""Tests for numerical raster normalization."""

import numpy as np
import pytest

from shared.config import NormalizationConfig
from sar_core.normalization import normalize_raster


@pytest.fixture
def config():
    return NormalizationConfig(
        db_min=-25.0,
        db_max=5.0,
    )


def test_db_normalization(config):
    data = np.array([
        [-25.0, -15.0, -5.0, 5.0]
    ])

    result = normalize_raster(
        data, config, input_units="db"
    )

    np.testing.assert_array_equal(
        result.data, [[0, 85, 170, 255]]
    )

    assert result.dtype == np.uint8
    assert not np.ma.getmaskarray(result).any()


def test_linear_intensity_normalization(config):
    db = np.array([
        [-25.0, -15.0, -5.0, 5.0]
    ])

    data = 10.0 ** (db / 10.0)

    result = normalize_raster(
        data,
        config,
        input_units="linear_intensity",
    )

    np.testing.assert_array_equal(
        result.data, [[0, 85, 170, 255]]
    )


def test_clipping(config):
    data = np.array([[-100.0, 100.0]])

    result = normalize_raster(
        data, config, input_units="db"
    )

    np.testing.assert_array_equal(
        result.data, [[0, 255]]
    )


def test_zero_and_negative_linear_intensities(config):
    data = np.array([[0.0, -1.0]])

    result = normalize_raster(
        data,
        config,
        input_units="linear_intensity",
    )

    np.testing.assert_array_equal(
        result.mask, [[False, True]]
    )

    assert result[0, 0] == 0


def test_preserve_nodata_mask(config):
    data = np.ma.array(
        [[-9999.0, -25.0, 5.0]],
        mask=[[True, False, False]],
    )

    result = normalize_raster(
        data, config, input_units="db"
    )

    np.testing.assert_array_equal(
        result.mask, data.mask
    )

    assert result.fill_value == 0
    assert result[0, 1] == 0
    assert result[0, 2] == 255


@pytest.mark.parametrize(
    "input_units",
    ["db", "linear_intensity"],
)
def test_mask_nonfinite_values(config, input_units):
    data = np.array([
        [np.nan, np.inf, -np.inf, 1.0]
    ])

    result = normalize_raster(
        data, config, input_units=input_units
    )

    np.testing.assert_array_equal(
        result.mask,
        [[True, True, True, False]],
    )


def test_multiband_shape_and_no_mutation(config):
    data = np.ma.array(
        np.full((2, 3, 4), -15.0),
        mask=False,
    )

    data.mask[1, 2, 3] = True

    original = data.copy()

    result = normalize_raster(
        data, config, input_units="db"
    )

    assert result.shape == (2, 3, 4)

    np.testing.assert_array_equal(
        result.mask, original.mask
    )

    np.testing.assert_array_equal(
        data.data, original.data
    )

    np.testing.assert_array_equal(
        data.mask, original.mask
    )


def test_all_masked(config):
    data = np.ma.masked_all(
        (2, 2), dtype=np.float32
    )

    result = normalize_raster(
        data, config, input_units="db"
    )

    assert result.mask.all()
    assert result.dtype == np.uint8


def test_custom_config():
    config = NormalizationConfig(
        db_min=-20.0,
        db_max=0.0,
    )

    result = normalize_raster(
        np.array([[-20.0, -10.0, 0.0]]),
        config,
        input_units="db",
    )

    np.testing.assert_array_equal(
        result.data, [[0, 128, 255]]
    )


def test_invalid_units(config):
    with pytest.raises(
        ValueError, match="Unsupported input units"
    ):
        normalize_raster(
            np.ones((2, 2)),
            config,
            input_units="amplitude",
        )


def test_reject_complex_values(config):
    with pytest.raises(
        ValueError, match="real numeric"
    ):
        normalize_raster(
            np.array([[1 + 2j]]),
            config,
            input_units="linear_intensity",
        )