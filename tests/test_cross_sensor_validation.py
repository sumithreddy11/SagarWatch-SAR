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
