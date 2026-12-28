"""Acquire and register a public AWS Open Data Sentinel-2 L2A COG scene via STAC."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import rasterio
import requests

from shared.integrity import compute_sha256
from shared.registry import DatasetRegistryStore
from shared.schemas import (
    DatasetProvenance,
    DatasetSensorType,
    RasterBandMeta,
    RasterDatasetMeta,
    SensorModality,
)


STAC_API_BASE = "https://earth-search.aws.element84.com/v1"
COLLECTION_ID = "sentinel-2-l2a"
DEFAULT_ITEM_ID = "S2A_45QTB_20241227_0_L2A"
TARGET_ASSETS = {
    "blue": ("B02", "Blue (490 nm)"),
    "green": ("B03", "Green (560 nm)"),
    "red": ("B04", "Red (665 nm)"),
    "nir": ("B08", "NIR (842 nm)"),
    "scl": ("SCL", "Scene Classification Layer"),
}


def download_asset(url: str, dest: Path, *, chunk_size: int = 4 * 1024 * 1024) -> int:
    """Stream an asset URL to disk and return total bytes written."""

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_suffix(dest.suffix + ".part")
    total = 0
    with requests.get(url, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        with tmp_path.open("wb") as handle:
            for chunk in resp.iter_content(chunk_size=chunk_size):
                if chunk:
                    handle.write(chunk)
                    total += len(chunk)
    tmp_path.replace(dest)
    return total


def acquire_scene(
    item_id: str = DEFAULT_ITEM_ID,
    *,
    raw_root: Path = Path("data/raw/environmental"),
    manifest_root: Path = Path("data/manifests"),
    registry_path: Path = Path("data/manifests/registry.json"),
) -> dict:
    """Fetch STAC metadata, download B02/B03/B04/B08/SCL, compute checksums, and register."""

    col_url = f"{STAC_API_BASE}/collections/{COLLECTION_ID}"
    item_url = f"{col_url}/items/{item_id}"

    col_meta = requests.get(col_url, timeout=30).json()
    item = requests.get(item_url, timeout=30).json()

    manifest_root.mkdir(parents=True, exist_ok=True)
    stac_out = manifest_root / f"{item_id}_stac.json"
    stac_out.write_text(json.dumps(item, indent=2), encoding="utf-8")

    scene_dir = raw_root / item_id
    scene_dir.mkdir(parents=True, exist_ok=True)

    obs_dt = item["properties"]["datetime"]
    cloud_cover = item["properties"].get("eo:cloud_cover")
    license_str = str(col_meta.get("license") or "Copernicus Sentinel data terms")

    registry = DatasetRegistryStore(registry_path)
    downloaded_records: list[dict] = []

    for asset_key, (band_code, band_desc) in TARGET_ASSETS.items():
        asset = item["assets"][asset_key]
        href = asset["href"]
        local_file = scene_dir / f"{band_code}.tif"

        if not local_file.is_file():
            download_asset(href, local_file)

        sha256 = compute_sha256(local_file)
        size_bytes = local_file.stat().st_size
        downloaded_at = datetime.now(timezone.utc)

        with rasterio.open(local_file) as src:
            crs_str = src.crs.to_string() if src.crs else "EPSG:4326"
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

        dataset_id = f"{item_id}_{band_code}"
        meta = RasterDatasetMeta(
            dataset_id=dataset_id,
            sensor=DatasetSensorType.SENTINEL_2,
            modality=SensorModality.OPTICAL,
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
                    name=band_code,
                    units="DN" if band_code != "SCL" else "class_code",
                    description=band_desc,
                )
            ],
            provenance=DatasetProvenance(
                provider="AWS Open Data / Element 84 Earth Search STAC",
                source_url=href,
                downloaded_at=downloaded_at,
                sha256=sha256,
                license=license_str,
                product_id=item_id,
                processing_level="L2A",
                limitations=[
                    f"STAC eo:cloud_cover={cloud_cover}%",
                    "Collection license reported by Earth Search as 'proprietary' (Copernicus Sentinel open terms apply; verify upstream terms)",
                    "Single-date observation; multi-temporal comparison requires additional acquisition dates",
                ],
            ),
        )
        registry.register(meta, overwrite=True)
        downloaded_records.append(
            {
                "dataset_id": dataset_id,
                "band_code": band_code,
                "path": local_file.as_posix(),
                "size_bytes": size_bytes,
                "sha256": sha256,
                "crs": crs_str,
                "width_px": width_px,
                "height_px": height_px,
                "dtype": dtype_str,
                "nodata": nodata_val,
                "source_url": href,
            }
        )

    registry.save()
    summary = {
        "item_id": item_id,
        "observation_datetime": obs_dt,
        "cloud_cover_pct": cloud_cover,
        "license": license_str,
        "stac_manifest": stac_out.as_posix(),
        "registry_path": registry_path.as_posix(),
        "bands": downloaded_records,
    }
    summary_path = manifest_root / f"{item_id}_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Acquire Sentinel-2 L2A COG bands from AWS Open Data via Earth Search STAC"
    )
    parser.add_argument("--item-id", default=DEFAULT_ITEM_ID)
    args = parser.parse_args()
    summary = acquire_scene(args.item_id)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
