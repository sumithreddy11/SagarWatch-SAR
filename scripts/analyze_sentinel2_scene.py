"""Validate and analyze a real acquired Sentinel-2 L2A COG scene."""

import argparse
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import Window

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.land_cover import classify_coastal_land_cover
from environmental_analysis.vegetation import compute_ndvi
from environmental_analysis.visualization import save_rgb_quicklook, save_sar_water_overview
from environmental_analysis.water import classify_water_optical
from evaluation.benchmark import measure_call
from evaluation.metrics import evaluate_binary_mask
from models.segmentation import LogisticWaterSegmenter, build_spatial_block_split
from sar_core.tiler import iter_raster_tiles
from shared.config import TilingConfig
from shared.registry import DatasetRegistryStore


DEFAULT_ITEM_ID = "S2A_45QTB_20241227_0_L2A"


def analyze_sentinel2_scene(
    item_id: str = DEFAULT_ITEM_ID,
    *,
    registry_path: Path = Path("data/manifests/registry.json"),
    output_dir: Path = Path("outputs/pipeline"),
    window_col_off: int = 7168,
    window_row_off: int = 6144,
    window_size: int = 2048,
) -> Path:
    """Verify integrity, run windowed ingestion, NDWI/NDVI/land-cover, and SCL evaluation."""

    output_dir.mkdir(parents=True, exist_ok=True)
    registry = DatasetRegistryStore(registry_path)

    band_ids = {
        code: f"{item_id}_{code}" for code in ("B02", "B03", "B04", "B08", "SCL")
    }
    integrity_results = {
        code: registry.verify_integrity(ds_id)
        for code, ds_id in band_ids.items()
    }
    for code, res in integrity_results.items():
        if not res.matches:
            raise RuntimeError(f"Integrity check failed for {code}: {res.reason}")

    b02_meta = registry.get(band_ids["B02"])
    b03_meta = registry.get(band_ids["B03"])
    b04_meta = registry.get(band_ids["B04"])
    b08_meta = registry.get(band_ids["B08"])
    scl_meta = registry.get(band_ids["SCL"])

    # Verify windowed tiler compatibility on real 10 m Sentinel-2 band (first tile)
    first_tile = next(
        iter_raster_tiles(
            b03_meta.source_path,
            TilingConfig(tile_size_px=800, overlap_px=128),
        )
    )

    win_10m = Window(window_col_off, window_row_off, window_size, window_size)
    win_20m = Window(
        window_col_off // 2,
        window_row_off // 2,
        window_size // 2,
        window_size // 2,
    )

    with (
        rasterio.open(b02_meta.source_path) as s_b02,
        rasterio.open(b03_meta.source_path) as s_b03,
        rasterio.open(b04_meta.source_path) as s_b04,
        rasterio.open(b08_meta.source_path) as s_b08,
        rasterio.open(scl_meta.source_path) as s_scl,
    ):
        b02 = s_b02.read(1, window=win_10m).astype(np.float64)
        b03 = s_b03.read(1, window=win_10m).astype(np.float64)
        b04 = s_b04.read(1, window=win_10m).astype(np.float64)
        b08 = s_b08.read(1, window=win_10m).astype(np.float64)
        scl = s_scl.read(
            1,
            window=win_20m,
            out_shape=(window_size, window_size),
            resampling=Resampling.nearest,
        )
        win_transform = s_b03.window_transform(win_10m)
        crs_str = s_b03.crs.to_string()

    transform_tuple = (
        float(win_transform.a),
        float(win_transform.b),
        float(win_transform.c),
        float(win_transform.d),
        float(win_transform.e),
        float(win_transform.f),
    )

    # Valid observation mask: non-zero L2A reflectance & clear SCL (exclude 0=nodata, 1=saturated, 3=shadow, 8/9/10=cloud/cirrus)
    cloud_or_invalid_scl = np.isin(scl, [0, 1, 3, 8, 9, 10])
    valid_mask = (b02 > 0) & (b03 > 0) & (b04 > 0) & (b08 > 0) & ~cloud_or_invalid_scl

    def _run_scientific_analysis():
        ndwi, water_res = classify_water_optical(
            b03,
            b08,
            index_name="ndwi",
            threshold=0.0,
            valid_mask=valid_mask,
            transform=transform_tuple,
            crs=crs_str,
        )
        ndvi_res = compute_ndvi(b08, b04, valid_mask=valid_mask)
        lc_res = classify_coastal_land_cover(
            water_res.mask, ndvi_res.index, valid_mask=valid_mask
        )
        return ndwi, water_res, ndvi_res, lc_res

    (ndwi, water_res, ndvi_res, lc_res), bench = measure_call(_run_scientific_analysis)

    # Independent reference mask from Sentinel-2 L2A Scene Classification Layer (SCL == 6 -> Water)
    scl_water_ref = np.full(scl.shape, 255, dtype=np.uint8)
    scl_water_ref[valid_mask] = np.where(scl[valid_mask] == 6, 1, 0)
    ndwi_vs_scl = evaluate_binary_mask(water_res.mask, scl_water_ref)

    # Phase 3: Spatial-block ML segmentation on real Sentinel-2 features vs SCL water
    valid_ml = valid_mask & np.isfinite(ndwi) & np.isfinite(ndvi_res.index)
    features = np.stack(
        [
            np.where(valid_ml, ndwi, 0.0),
            np.where(valid_ml, ndvi_res.index, 0.0),
            np.where(valid_ml, b03 / 10000.0, 0.0),
            np.where(valid_ml, b08 / 10000.0, 0.0),
        ],
        axis=-1,
    )
    split = build_spatial_block_split(
        scl.shape, train_fraction=0.6, val_fraction=0.2, axis="rows"
    )
    ml_model = LogisticWaterSegmenter(threshold=0.5)
    ml_train_stats = ml_model.fit(features, scl_water_ref, split.train_mask)
    ml_model_path = ml_model.export_json(output_dir / f"{item_id}_ml_segmenter.json")
    ml_pred = ml_model.predict(features, valid_mask=valid_ml)
    ml_vs_scl_test = evaluate_binary_mask(
        ml_pred, scl_water_ref, valid_mask=split.test_mask
    )

    # Visualizations (true-color stretch 0..3000 DN -> 0..255 + NDWI/Water overview)
    rgb_u8 = np.clip(np.stack([b04, b03, b02]) / 3000.0 * 255.0, 0, 255).astype(np.uint8)
    rgb_png = save_rgb_quicklook(
        rgb_u8,
        output_dir / f"{item_id}_rgb_quicklook.png",
        valid_mask=valid_mask,
        title=f"Sentinel-2 L2A True Color ({item_id}, {window_size}x{window_size} @ 10m)",
    )
    water_png = save_sar_water_overview(
        ndwi,
        water_res.mask,
        output_dir / f"{item_id}_ndwi_water.png",
        title=f"Sentinel-2 NDWI & Water Mask ({item_id})",
        vmin=-0.8,
        vmax=0.8,
    )

    store = ResultsStore(output_dir / "results")
    record = store.save_run(
        "sentinel2-chilika-l2a",
        mode="sentinel2-l2a",
        is_synthetic=False,
        summary={
            "item_id": item_id,
            "crs": crs_str,
            "window_dimensions": f"{window_size}x{window_size}",
            "tiler_first_tile_shape": str(first_tile.data.shape),
            "all_5_bands_sha256_verified": all(r.matches for r in integrity_results.values()),
            "valid_pixel_fraction": round(float(valid_mask.mean()), 4),
            "water_area_km2": round(water_res.water_area_km2 or 0.0, 4),
            "water_fraction": round(water_res.water_fraction or 0.0, 4),
            "ndvi_mean": round(ndvi_res.mean_value or 0.0, 4),
            "dense_vegetation_fraction": round(ndvi_res.dense_vegetation_fraction or 0.0, 4),
            "land_cover_water_fraction": round(lc_res.class_fractions["surface_water"], 4),
            "land_cover_bare_fraction": round(lc_res.class_fractions["bare_or_built"], 4),
            "elapsed_seconds": round(bench.elapsed_seconds, 4),
            "peak_python_memory_mb": round(bench.peak_python_memory_mb, 3),
        },
        metrics={
            "ndwi_vs_scl_iou": round(ndwi_vs_scl.iou or 0.0, 4),
            "ndwi_vs_scl_dice": round(ndwi_vs_scl.dice or 0.0, 4),
            "ndwi_vs_scl_f1": round(ndwi_vs_scl.f1 or 0.0, 4),
            "ndwi_vs_scl_kappa": round(ndwi_vs_scl.cohens_kappa or 0.0, 4),
            "ml_vs_scl_test_iou": round(ml_vs_scl_test.iou or 0.0, 4),
            "ml_vs_scl_test_f1": round(ml_vs_scl_test.f1 or 0.0, 4),
            "ml_train_bce_loss": round(ml_train_stats["train_bce_loss"], 4),
        },
        artifacts=[rgb_png.name, water_png.name, ml_model_path.name],
        limitations=[
            f"Evaluated on a {window_size}x{window_size} (10m) coastal subset of {item_id} (Chilika Lagoon, Odisha).",
            "Reference water mask is Sentinel-2 L2A Scene Classification Layer (SCL==6) upsampled from 20m to 10m; SCL itself has known Sen2Cor classification uncertainty along shallow turbid shorelines.",
            "Single-date observation (2024-12-27); multi-temporal change and SAR-optical fusion require additional acquisition dates.",
        ],
    )

    md_path, html_path = write_reports(
        record,
        output_dir,
        image_rel_paths=[rgb_png.name, water_png.name],
    )
    print(f"Sentinel-2 analysis complete: {html_path} | {md_path}")
    return html_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze acquired Sentinel-2 L2A COG scene")
    parser.add_argument("--item-id", default=DEFAULT_ITEM_ID)
    parser.add_argument("--output-dir", default="outputs/pipeline")
    args = parser.parse_args()
    analyze_sentinel2_scene(args.item_id, output_dir=Path(args.output_dir))


if __name__ == "__main__":
    main()
