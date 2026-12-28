"""Integration tests for Sentinel-1 RTC acquisition and cross-sensor alignment."""

from pathlib import Path

import pytest

from shared.registry import DatasetRegistryStore


S1_VV = Path(
    "data/raw/environmental/S1A_IW_GRDH_1SDV_20241220T001401_20241220T001426_057068_0703B1_rtc/VV.tif"
)
REGISTRY_PATH = Path("data/manifests/registry.json")


@pytest.mark.skipif(
    not S1_VV.is_file() or not REGISTRY_PATH.is_file(),
    reason="Local Sentinel-1 RTC dataset not present",
)
def test_sentinel1_rtc_registered_and_checksum_verified():
    store = DatasetRegistryStore(REGISTRY_PATH)
    ds_id = "S1A_IW_GRDH_1SDV_20241220T001401_20241220T001426_057068_0703B1_rtc_VV"
    meta = store.get(ds_id)
    assert meta.provenance.processing_level == "RTC"
    assert "token=" not in str(meta.provenance.source_url)
    res = store.verify_integrity(ds_id)
    assert res.exists is True and res.matches is True


def test_cross_sensor_reprojection_and_metrics_workflow(tmp_path: Path):
    """CI-safe synthetic cross-sensor workflow test (reproject, mask, threshold, metrics)."""

    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject

    from environmental_analysis.water import classify_water_optical, classify_water_sar
    from evaluation.metrics import evaluate_binary_mask

    h, w = 32, 32
    dst_t = from_origin(300000.0, 2200000.0, 10.0, 10.0)
    src_t = from_origin(300005.0, 2200005.0, 10.0, 10.0)

    sar_src = np.full((h, w), 0.15, dtype=np.float32)
    sar_src[:, :16] = 0.01
    sar_path = tmp_path / "s1_vv.tif"
    with rasterio.open(
        sar_path,
        "w",
        driver="GTiff",
        height=h,
        width=w,
        count=1,
        dtype="float32",
        crs="EPSG:32645",
        transform=src_t,
        nodata=-32768.0,
    ) as dst:
        dst.write(sar_src, 1)

    reproj = np.full((h, w), np.nan, dtype=np.float32)
    with rasterio.open(sar_path) as src:
        reproject(
            source=rasterio.band(src, 1),
            destination=reproj,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=src.nodata,
            dst_transform=dst_t,
            dst_crs="EPSG:32645",
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )

    b03 = np.full((h, w), 400.0)
    b08 = np.full((h, w), 1200.0)
    b08[:, :16] = 200.0
    valid = np.isfinite(reproj) & (reproj > 0)

    _, opt = classify_water_optical(b03, b08, valid_mask=valid, transform=tuple(dst_t)[:6], crs="EPSG:32645")
    sar = classify_water_sar(reproj, units="linear", valid_mask=valid, transform=tuple(dst_t)[:6], crs="EPSG:32645")
    metrics = evaluate_binary_mask(sar.mask, opt.mask)
    assert metrics.evaluated_pixels > 0
    assert metrics.iou is not None and metrics.iou > 0.85
