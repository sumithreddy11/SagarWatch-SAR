"""Tests for water mapping, vegetation indices, land cover, and visualization."""

from pathlib import Path

import numpy as np
import pytest

from environmental_analysis.land_cover import (
    CLASS_BARE_OR_URBAN,
    CLASS_DENSE_VEGETATION,
    CLASS_NODATA,
    CLASS_SPARSE_VEGETATION,
    CLASS_WATER,
    classify_coastal_land_cover,
)
from environmental_analysis.vegetation import compute_ndvi
from environmental_analysis.visualization import (
    save_change_map,
    save_rgb_quicklook,
    save_sar_water_overview,
)
from environmental_analysis.water import (
    classify_water_optical,
    classify_water_sar,
)


def test_classify_water_sar_otsu_and_area():
    arr = np.full((20, 20), -7.0, dtype=np.float64)
    arr[:, :10] = -19.0
    arr[0, 0] = np.nan

    res = classify_water_sar(
        arr,
        units="db",
        transform=(10.0, 0.0, 0.0, 0.0, -10.0, 200.0),
        crs="EPSG:32645",
    )
    assert res.method == "sar_otsu_db"
    assert res.mask[0, 0] == 255
    assert res.masked_pixels == 1
    assert res.water_pixels == 199
    assert res.non_water_pixels == 200
    assert res.pixel_area_m2 == pytest.approx(100.0)
    assert res.water_area_km2 == pytest.approx(199 * 100.0 / 1_000_000.0)


def test_classify_water_sar_linear_mode_and_negative_masking():
    linear = np.array([[0.01, -0.5], [0.5, 0.6]])
    res = classify_water_sar(linear, units="linear", threshold_db=-10.0)
    assert res.mask[0, 1] == 255  # negative linear masked
    assert res.mask[0, 0] == 1  # -20 dB <= -10 dB -> water
    assert res.mask[1, 0] == 0


def test_classify_water_sar_rejects_geographic_crs_for_area():
    arr = np.array([[-18.0, -7.0]])
    with pytest.raises(ValueError, match="projected"):
        classify_water_sar(
            arr,
            units="db",
            threshold_db=-12.0,
            transform=(0.01, 0.0, 0.0, 0.0, -0.01, 1.0),
            crs="EPSG:4326",
        )


def test_classify_water_optical_ndwi_and_div_zero_mask():
    green = np.array([[0.4, 0.1, 0.0]])
    nir = np.array([[0.1, 0.5, 0.0]])
    ndwi, res = classify_water_optical(green, nir, index_name="ndwi", threshold=0.0)
    assert ndwi[0, 0] == pytest.approx(0.6)
    assert res.mask[0, 0] == 1
    assert res.mask[0, 1] == 0
    assert res.mask[0, 2] == 255


def test_compute_ndvi_stats():
    nir = np.array([[0.8, 0.4, 0.1, 0.0]])
    red = np.array([[0.1, 0.2, 0.3, 0.0]])
    res = compute_ndvi(nir, red)
    assert res.valid_pixels == 3
    assert res.masked_pixels == 1
    assert res.dense_vegetation_fraction == pytest.approx(1 / 3)
    assert res.sparse_vegetation_fraction == pytest.approx(1 / 3)


def test_classify_coastal_land_cover():
    water = np.array([[1, 0, 0, 0, 255]], dtype=np.uint8)
    ndvi = np.array([[-0.1, 0.05, 0.3, 0.7, 0.8]])
    res = classify_coastal_land_cover(water, ndvi)
    assert res.classes[0, 0] == CLASS_WATER
    assert res.classes[0, 1] == CLASS_BARE_OR_URBAN
    assert res.classes[0, 2] == CLASS_SPARSE_VEGETATION
    assert res.classes[0, 3] == CLASS_DENSE_VEGETATION
    assert res.classes[0, 4] == CLASS_NODATA
    assert res.valid_pixels == 4


def test_visualization_outputs_created(tmp_path: Path):
    sar = np.full((16, 16), -12.0)
    sar[:, :8] = -20.0
    mask = np.where(sar < -15.0, 1, 0).astype(np.uint8)
    change = np.where(sar < -15.0, 2, 0).astype(np.uint8)
    rgb = np.zeros((3, 16, 16), dtype=np.uint8)
    rgb[1] = 120

    p1 = save_sar_water_overview(sar, mask, tmp_path / "sar.png")
    p2 = save_rgb_quicklook(rgb, tmp_path / "rgb.png")
    p3 = save_change_map(change, tmp_path / "chg.png")
    for path in (p1, p2, p3):
        assert path.is_file() and path.stat().st_size > 100
