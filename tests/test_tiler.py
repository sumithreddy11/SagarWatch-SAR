
"""Tests for windowed raster ingestion."""

import numpy as np
import pytest
import rasterio

from rasterio.transform import from_origin
from rasterio.windows import Window

from shared.config import TilingConfig
from sar_core.tiler import (
    axis_offsets,
    generate_windows,
    iter_raster_tiles,
)


@pytest.fixture
def config():
    return TilingConfig(
        tile_size_px=800,
        overlap_px=128,
    )


@pytest.fixture
def synthetic_raster(tmp_path):
    path = tmp_path / "synthetic.tif"

    data = np.ones(
        (1000, 1000),
        dtype=np.float32,
    )

    data[0, 0] = -9999

    with rasterio.open(
        path,
        mode="w",
        driver="GTiff",
        width=1000,
        height=1000,
        count=1,
        dtype="float32",
        crs="EPSG:32643",
        transform=from_origin(
            500000, 2000000, 10, 10
        ),
        nodata=-9999,
    ) as dataset:
        dataset.write(data, 1)

    return path


def test_axis_offsets():
    offsets = list(
        axis_offsets(1500, 800, 672)
    )

    assert offsets == [0, 672, 1344]


def test_small_image(config):
    windows = list(
        generate_windows(400, 300, config)
    )

    assert windows == [
        Window(0, 0, 400, 300)
    ]


def test_window_count(config):
    windows = list(
        generate_windows(1000, 1000, config)
    )

    assert len(windows) == 4


def test_edge_window(config):
    windows = list(
        generate_windows(1000, 1000, config)
    )

    assert windows[-1] == Window(
        672, 672, 328, 328
    )


def test_invalid_raster_dimensions(config):
    with pytest.raises(ValueError):
        list(generate_windows(0, 1000, config))


def test_read_raster_tile(
    synthetic_raster, config
):
    tiles = iter_raster_tiles(
        synthetic_raster, config
    )

    try:
        tile = next(tiles)

        assert tile.data.shape == (
            1, 800, 800
        )

        assert tile.data[0, 10, 10] == 1

    finally:
        tiles.close()


def test_preserve_nodata(
    synthetic_raster, config
):
    tiles = iter_raster_tiles(
        synthetic_raster, config
    )

    try:
        tile = next(tiles)

        assert bool(tile.data.mask[0, 0, 0])
        assert not bool(tile.data.mask[0, 1, 1])

    finally:
        tiles.close()


def test_preserve_spatial_metadata(
    synthetic_raster, config
):
    tiles = iter_raster_tiles(
        synthetic_raster, config
    )

    try:
        next(tiles)
        tile = next(tiles)

        assert tile.crs.to_epsg() == 32643
        assert tile.transform.c == 506720
        assert tile.transform.f == 2000000

    finally:
        tiles.close()
