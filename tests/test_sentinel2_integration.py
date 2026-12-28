"""Integration tests against the optional local Sentinel-2 L2A COG dataset."""

from pathlib import Path

import pytest

from sar_core.tiler import iter_raster_tiles
from shared.config import TilingConfig
from shared.registry import DatasetRegistryStore


SCENE_DIR = Path("data/raw/environmental/S2A_45QTB_20241227_0_L2A")
REGISTRY_PATH = Path("data/manifests/registry.json")

pytestmark = pytest.mark.skipif(
    not (SCENE_DIR / "B03.tif").is_file() or not REGISTRY_PATH.is_file(),
    reason="Local Sentinel-2 L2A COG dataset not present",
)


def test_sentinel2_registered_bands_integrity():
    store = DatasetRegistryStore(REGISTRY_PATH)
    for band in ("B02", "B03", "B04", "B08", "SCL"):
        res = store.verify_integrity(f"S2A_45QTB_20241227_0_L2A_{band}")
        assert res.exists is True
        assert res.matches is True


def test_sentinel2_windowed_tiling_first_tile():
    tile = next(
        iter_raster_tiles(
            SCENE_DIR / "B03.tif",
            TilingConfig(tile_size_px=800, overlap_px=128),
        )
    )
    assert tile.data.shape == (1, 800, 800)
    assert str(tile.crs) == "EPSG:32645"
