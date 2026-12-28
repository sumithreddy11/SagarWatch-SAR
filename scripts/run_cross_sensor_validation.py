"""Cross-sensor validation: Sentinel-1 RTC (SAR) vs Sentinel-2 L2A (Optical) over Chilika Lagoon."""

import argparse
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.change import compute_water_change
from environmental_analysis.temporal import SCL_INVALID_CLASSES, read_aligned_sentinel2_window
from environmental_analysis.visualization import save_change_map, save_sar_water_overview
from environmental_analysis.water import classify_water_optical, classify_water_sar
from evaluation.benchmark import measure_call
from evaluation.metrics import evaluate_binary_mask
from shared.registry import DatasetRegistryStore


S1_ITEM_ID = "S1A_IW_GRDH_1SDV_20241220T001401_20241220T001426_057068_0703B1_rtc"
S2_ITEM_ID = "S2A_45QTB_20241227_0_L2A"


def run_cross_sensor_validation(
    *,
    s1_item_id: str = S1_ITEM_ID,
    s2_item_id: str = S2_ITEM_ID,
    raw_root: Path = Path("data/raw/environmental"),
    manifest_root: Path = Path("data/manifests"),
    output_dir: Path = Path("outputs/pipeline"),
    col_off: int = 7168,
    row_off: int = 6144,
    window_size: int = 2048,
) -> Path:
    """Reproject Sentinel-1 RTC VV onto Sentinel-2 10m window and compare water extent."""

    output_dir.mkdir(parents=True, exist_ok=True)
    registry = DatasetRegistryStore(manifest_root / "registry.json")

    s1_check = registry.verify_integrity(f"{s1_item_id}_VV")
    if not s1_check.matches:
        raise RuntimeError(f"Sentinel-1 RTC integrity failed: {s1_check.reason}")
    for band in ("B03", "B08", "SCL"):
        s2_check = registry.verify_integrity(f"{s2_item_id}_{band}")
        if not s2_check.matches:
            raise RuntimeError(f"Sentinel-2 {band} integrity failed: {s2_check.reason}")

    def _run():
        s2_bands, s2_scl, transform_tuple, crs_str = read_aligned_sentinel2_window(
            raw_root / s2_item_id, col_off=col_off, row_off=row_off, size=window_size
        )
        dst_transform = rasterio.Affine(*transform_tuple)
        s1_vv_reproj = np.full((window_size, window_size), np.nan, dtype=np.float32)

        with rasterio.open(raw_root / s1_item_id / "VV.tif") as s1_src:
            reproject(
                source=rasterio.band(s1_src, 1),
                destination=s1_vv_reproj,
                src_transform=s1_src.transform,
                src_crs=s1_src.crs,
                src_nodata=s1_src.nodata,
                dst_transform=dst_transform,
                dst_crs=crs_str,
                dst_nodata=np.nan,
                resampling=Resampling.bilinear,
            )

        s2_clear = (
            (s2_bands["B03"] > 0)
            & (s2_bands["B08"] > 0)
            & ~np.isin(s2_scl, SCL_INVALID_CLASSES)
        )
        s1_valid = np.isfinite(s1_vv_reproj) & (s1_vv_reproj > 0.0)
        common_valid = s2_clear & s1_valid

        _, opt_water = classify_water_optical(
            s2_bands["B03"],
            s2_bands["B08"],
            index_name="ndwi",
            threshold=0.0,
            valid_mask=common_valid,
            transform=transform_tuple,
            crs=crs_str,
        )
        sar_water = classify_water_sar(
            s1_vv_reproj,
            units="linear",
            valid_mask=common_valid,
            transform=transform_tuple,
            crs=crs_str,
        )
        cross_metrics = evaluate_binary_mask(sar_water.mask, opt_water.mask)
        disagreement = compute_water_change(
            opt_water.mask, sar_water.mask, transform=transform_tuple, crs=crs_str
        )
        sar_db = 10.0 * np.log10(np.where(common_valid, np.maximum(s1_vv_reproj, 1e-12), np.nan))
        return sar_db, opt_water, sar_water, cross_metrics, disagreement, common_valid, crs_str

    (sar_db, opt_water, sar_water, cross_metrics, disagreement, common_valid, crs_str), bench = measure_call(_run)

    p_sar = save_sar_water_overview(
        sar_db,
        sar_water.mask,
        output_dir / "chilika_s1_rtc_water_overview.png",
        title="Sentinel-1 RTC VV (2024-12-20) & Otsu Water Mask",
    )
    p_diff = save_change_map(
        disagreement.change_map,
        output_dir / "chilika_s1_vs_s2_agreement.png",
        title="Cross-Sensor Agreement (S2 2024-12-27 vs S1 RTC 2024-12-20)",
    )

    store = ResultsStore(out_dir := (output_dir / "results"))
    record = store.save_run(
        "chilika-cross-sensor-s1rtc-s2l2a",
        mode="cross-sensor-s1-s2",
        is_synthetic=False,
        summary={
            "s1_item_id": s1_item_id,
            "s1_processing_level": "RTC (gamma0 linear, NOT raw GRD)",
            "s1_date": "2024-12-20T00:14:14Z",
            "s2_item_id": s2_item_id,
            "s2_date": "2024-12-27T05:03:22Z",
            "observation_gap_days": 7,
            "crs": crs_str,
            "window_dimensions": f"{window_size}x{window_size}",
            "common_valid_fraction": round(float(common_valid.mean()), 4),
            "sar_otsu_threshold_db": round(sar_water.threshold_used, 3),
            "sar_water_area_km2": round(sar_water.water_area_km2 or 0.0, 4),
            "optical_water_area_km2": round(opt_water.water_area_km2 or 0.0, 4),
            "area_difference_km2": round((sar_water.water_area_km2 or 0.0) - (opt_water.water_area_km2 or 0.0), 4),
            "elapsed_seconds": round(bench.elapsed_seconds, 4),
            "peak_python_memory_mb": round(bench.peak_python_memory_mb, 3),
        },
        metrics={
            "sar_vs_optical_iou": round(cross_metrics.iou or 0.0, 4),
            "sar_vs_optical_dice": round(cross_metrics.dice or 0.0, 4),
            "sar_vs_optical_f1": round(cross_metrics.f1 or 0.0, 4),
            "sar_vs_optical_precision": round(cross_metrics.precision or 0.0, 4),
            "sar_vs_optical_recall": round(cross_metrics.recall or 0.0, 4),
            "sar_vs_optical_kappa": round(cross_metrics.cohens_kappa or 0.0, 4),
            "confusion_tp_fp_fn_tn": [
                cross_metrics.tp,
                cross_metrics.fp,
                cross_metrics.fn,
                cross_metrics.tn,
            ],
            "evaluated_and_excluded_pixels": [
                cross_metrics.evaluated_pixels,
                cross_metrics.excluded_pixels,
            ],
        },
        artifacts=[p_sar.name, p_diff.name],
        limitations=[
            "Sentinel-1 product is Radiometrically Terrain Corrected (RTC, linear gamma0) from Planetary Computer, NOT raw Level-1 GRD.",
            "7-day observation gap (2024-12-20 vs 2024-12-27) introduces real tidal/wind-induced shoreline and surface-roughness differences.",
            "SAR Otsu thresholding is sensitive to wind-roughened open water (higher backscatter) and emergent aquatic vegetation/speckle.",
            "Cross-sensor agreement measures spatial consistency between SAR and optical water masks, not independent ground-truth accuracy.",
        ],
    )
    md_path, html_path = write_reports(
        record, output_dir, image_rel_paths=[p_sar.name, p_diff.name]
    )
    print(f"Cross-sensor validation complete: {html_path} | {md_path}")
    return html_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-sensor S1 RTC vs S2 L2A validation")
    parser.add_argument("--output-dir", default="outputs/pipeline")
    args = parser.parse_args()
    run_cross_sensor_validation(output_dir=Path(args.output_dir))


if __name__ == "__main__":
    main()
