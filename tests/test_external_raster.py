"""Integration tests for an external optical GeoTIFF."""

from pathlib import Path

import numpy as np
import pytest
import rasterio

from rasterio.windows import Window

from shared.config import TilingConfig
from sar_core.tiler import iter_raster_tiles


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RASTER_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "validation"
    / "RGB.byte.tif"
)


@pytest.fixture
def external_raster():
    """Provide the optional external optical fixture."""

    if not RASTER_PATH.is_file():
        pytest.skip(
            "External optical raster fixture is unavailable"
        )

    return RASTER_PATH


@pytest.fixture
def config():
    return TilingConfig(
        tile_size_px=800,
        overlap_px=128,
    )


def test_external_dataset_properties(external_raster):
    with rasterio.open(external_raster) as dataset:
        assert dataset.driver == "GTiff"
        assert dataset.width == 791
        assert dataset.height == 718
        assert dataset.count == 3
        assert dataset.dtypes == (
            "uint8", "uint8", "uint8"
        )


def test_external_single_window(
    external_raster, config
):
    tiles = list(
        iter_raster_tiles(external_raster, config)
    )

    assert len(tiles) == 1
    assert tiles[0].window == Window(
        0, 0, 791, 718
    )


def test_external_multiband_preservation(
    external_raster, config
):
    tile = next(iter(
        list(iter_raster_tiles(external_raster, config))
    ))

    assert tile.data.shape == (3, 718, 791)
    assert tile.data.dtype == np.uint8


def test_external_pixel_consistency(
    external_raster, config
):
    with rasterio.open(external_raster) as dataset:
        expected = dataset.read(masked=True)

    tiles = list(
        iter_raster_tiles(external_raster, config)
    )

    actual = tiles[0].data

    np.testing.assert_array_equal(
        actual.compressed(),
        expected.compressed(),
    )


def test_external_nodata_preservation(
    external_raster, config
):
    with rasterio.open(external_raster) as dataset:
        expected = dataset.read(masked=True)

    tiles = list(
        iter_raster_tiles(external_raster, config)
    )

    actual = tiles[0].data

    np.testing.assert_array_equal(
        np.ma.getmaskarray(actual),
        np.ma.getmaskarray(expected),
    )

    assert actual.count() == 1148458

    assert np.ma.count_masked(actual) == 555356


def test_external_spatial_metadata(
    external_raster, config
):
    with rasterio.open(external_raster) as dataset:
        expected_crs = dataset.crs
        expected_transform = dataset.transform

    tiles = list(
        iter_raster_tiles(external_raster, config)
    )

    tile = tiles[0]

    assert tile.crs == expected_crs
    assert tile.crs.to_epsg() == 32618
    assert tile.transform == expected_transform