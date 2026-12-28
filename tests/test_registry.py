"""Tests for file-backed DatasetRegistryStore."""

from pathlib import Path

import pytest

from shared.integrity import compute_sha256
from shared.registry import DatasetRegistryStore
from shared.schemas import RasterDatasetMeta


def _sample_meta(dataset_id: str, file_path: Path, sha256: str) -> RasterDatasetMeta:
    return RasterDatasetMeta.model_validate(
        {
            "dataset_id": dataset_id,
            "sensor": "Sentinel-1",
            "modality": "sar",
            "source_path": str(file_path),
            "crs": "EPSG:32645",
            "transform": [10.0, 0.0, 0.0, 0.0, -10.0, 100.0],
            "width_px": 10,
            "height_px": 10,
            "band_count": 1,
            "bands": [{"band_index": 1, "dtype": "float32", "nodata": None}],
            "provenance": {
                "provider": "ESA",
                "source_url": "https://example.org/scene.tif",
                "downloaded_at": "2026-12-27T00:00:00+00:00",
                "sha256": sha256,
            },
        }
    )


def test_registry_register_save_reload_and_verify(tmp_path: Path):
    data_file = tmp_path / "scene.tif"
    data_file.write_bytes(b"sentinel-test-bytes")
    digest = compute_sha256(data_file)

    reg_path = tmp_path / "registry.json"
    store = DatasetRegistryStore(reg_path)
    store.register(_sample_meta("s1-test", data_file, digest))
    store.save()

    reloaded = DatasetRegistryStore(reg_path)
    assert len(reloaded.list_datasets()) == 1
    assert reloaded.get("s1-test").dataset_id == "s1-test"
    check = reloaded.verify_integrity("s1-test")
    assert check.matches is True


def test_registry_rejects_duplicate_dataset_id(tmp_path: Path):
    data_file = tmp_path / "scene.tif"
    data_file.write_bytes(b"abc")
    digest = compute_sha256(data_file)

    store = DatasetRegistryStore(tmp_path / "registry.json")
    store.register(_sample_meta("dup-id", data_file, digest))
    with pytest.raises(ValueError, match="already registered"):
        store.register(_sample_meta("dup-id", data_file, digest))


def test_registry_missing_lookup_raises(tmp_path: Path):
    store = DatasetRegistryStore(tmp_path / "registry.json")
    with pytest.raises(KeyError):
        store.get("nonexistent")
