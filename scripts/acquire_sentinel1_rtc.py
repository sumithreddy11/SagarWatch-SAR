"""Acquire and register a public Planetary Computer Sentinel-1 RTC COG scene."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import rasterio
import requests

from scripts.acquire_sentinel2_stac import download_asset
from shared.integrity import compute_sha256
from shared.registry import DatasetRegistryStore
from shared.schemas import (
    DatasetProvenance,
    DatasetSensorType,
    RasterBandMeta,
    RasterDatasetMeta,
    SensorModality,
)


PC_STAC_BASE = "https://planetarycomputer.microsoft.com/api/stac/v1"
PC_SAS_URL = "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-1-rtc"
DEFAULT_ITEM_ID = "S1A_IW_GRDH_1SDV_20241220T001401_20241220T001426_057068_0703B1_rtc"


def acquire_sentinel1_rtc(
    item_id: str = DEFAULT_ITEM_ID,
    *,
    raw_root: Path = Path("data/raw/environmental"),
    manifest_root: Path = Path("data/manifests"),
    registry_path: Path = Path("data/manifests/registry.json"),
) -> dict:
    """Fetch STAC metadata, download VV RTC band via anonymous SAS, and register."""

    col_meta = requests.get(f"{PC_STAC_BASE}/collections/sentinel-1-rtc", timeout=30).json()
    item = requests.get(
        f"{PC_STAC_BASE}/collections/sentinel-1-rtc/items/{item_id}", timeout=30
    ).json()
    sas_token = requests.get(PC_SAS_URL, timeout=30).json()["token"]

    manifest_root.mkdir(parents=True, exist_ok=True)
    stac_out = manifest_root / f"{item_id}_stac.json"
    stac_out.write_text(json.dumps(item, indent=2), encoding="utf-8")

    scene_dir = raw_root / item_id
    scene_dir.mkdir(parents=True, exist_ok=True)

    raw_href = item["assets"]["vv"]["href"]  # clean URL without SAS token
    signed_url = f"{raw_href}?{sas_token}"
    local_file = scene_dir / "VV.tif"

    if not local_file.is_file():
        download_asset(signed_url, local_file)

    sha256 = compute_sha256(local_file)
    size_bytes = local_file.stat().st_size

    with rasterio.open(local_file) as src:
        crs_str = src.crs.to_string() if src.crs else "EPSG:32645"
        t = src.transform
        transform_tuple = (
            float(t.a),
            float(t.b),
            float(t.c),
            float(t.d),
            float(t.e),
            float(t.f),
        )
        dtype_str = str(src.dtypes[0])
        nodata_val = src.nodata
        width_px = int(src.width)
        height_px = int(src.height)

    obs_dt = item["properties"]["datetime"]
    license_str = str(col_meta.get("license") or "CC-BY-4.0 / Copernicus Sentinel")

    registry = DatasetRegistryStore(registry_path)
    dataset_id = f"{item_id}_VV"
    meta = RasterDatasetMeta(
        dataset_id=dataset_id,
        sensor=DatasetSensorType.SENTINEL_1,
        modality=SensorModality.SAR,
        observation_time=obs_dt,
        source_path=local_file.as_posix(),
        crs=crs_str,
        transform=transform_tuple,
        width_px=width_px,
        height_px=height_px,
        band_count=1,
        bands=[
            RasterBandMeta(
                band_index=1,
                dtype=dtype_str,
                nodata=nodata_val,
                name="VV",
                units="linear_gamma0",
                description="Sentinel-1 RTC VV linear gamma-naught backscatter",
            )
        ],
        provenance=DatasetProvenance(
            provider="Microsoft Planetary Computer (Sentinel-1 RTC)",
            source_url=raw_href,
            downloaded_at=datetime.now(timezone.utc),
            sha256=sha256,
            license=license_str,
            product_id=item_id,
            processing_level="RTC",
            limitations=[
                "Radiometrically Terrain Corrected (RTC) gamma0 linear backscatter; NOT raw Level-1 GRD.",
                "Temporary SAS token used for anonymous download is intentionally excluded from provenance.",
            ],
        ),
    )
    registry.register(meta, overwrite=True)
    registry.save()

    summary = {
        "dataset_id": dataset_id,
        "item_id": item_id,
        "observation_datetime": obs_dt,
        "license": license_str,
        "path": local_file.as_posix(),
        "size_bytes": size_bytes,
        "sha256": sha256,
        "crs": crs_str,
        "width_px": width_px,
        "height_px": height_px,
        "dtype": dtype_str,
        "nodata": nodata_val,
    }
    (manifest_root / f"{item_id}_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Acquire Sentinel-1 RTC VV band")
    parser.add_argument("--item-id", default=DEFAULT_ITEM_ID)
    args = parser.parse_args()
    print(json.dumps(acquire_sentinel1_rtc(args.item_id), indent=2))


if __name__ == "__main__":
    main()
