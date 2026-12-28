"""Phase 4 real-data multi-temporal Sentinel-2 L2A validation for Chilika Lagoon."""

import argparse
import json
from pathlib import Path

import numpy as np

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.temporal import (
    SCL_WATER_CLASS,
    compare_bitemporal_observations,
    convert_sentinel2_dn_to_reflectance,
    read_aligned_sentinel2_window,
    verify_raster_pair_alignment,
)
from environmental_analysis.visualization import save_change_map, save_rgb_quicklook
from evaluation.benchmark import measure_call
from evaluation.metrics import evaluate_binary_mask
from shared.registry import DatasetRegistryStore


ITEM_T1 = "S2A_45QTB_20240302_0_L2A"
ITEM_T2 = "S2A_45QTB_20241227_0_L2A"


def run_phase4_temporal(
    *,
    item_t1: str = ITEM_T1,
    item_t2: str = ITEM_T2,
    raw_root: Path = Path("data/raw/environmental"),
    manifest_root: Path = Path("data/manifests"),
    output_dir: Path = Path("outputs/pipeline"),
    col_off: int = 7168,
    row_off: int = 6144,
    window_size: int = 2048,
) -> Path:
    """Verify checksums, alignment, radiometric metadata, and bi-temporal changes."""

    output_dir.mkdir(parents=True, exist_ok=True)
    registry = DatasetRegistryStore(manifest_root / "registry.json")

    for item in (item_t1, item_t2):
        for band in ("B02", "B03", "B04", "B08", "SCL"):
            res = registry.verify_integrity(f"{item}_{band}")
            if not res.matches:
                raise RuntimeError(f"Checksum mismatch for {item}_{band}: {res.reason}")

    dir_t1 = raw_root / item_t1
    dir_t2 = raw_root / item_t2
    for band in ("B02", "B03", "B04", "B08", "SCL"):
        verify_raster_pair_alignment(dir_t1 / f"{band}.tif", dir_t2 / f"{band}.tif")

    stac_t1 = json.loads((manifest_root / f"{item_t1}_stac.json").read_text(encoding="utf-8"))
    stac_t2 = json.loads((manifest_root / f"{item_t2}_stac.json").read_text(encoding="utf-8"))
    rb_t1 = stac_t1["assets"]["green"]["raster:bands"][0]
    rb_t2 = stac_t2["assets"]["green"]["raster:bands"][0]
    scale = float(rb_t1.get("scale", 0.0001))
    boa_applied_t1 = stac_t1["properties"].get("earthsearch:boa_offset_applied")
    boa_applied_t2 = stac_t2["properties"].get("earthsearch:boa_offset_applied")
    offset_t1 = 0.0 if boa_applied_t1 else float(rb_t1.get("offset", 0.0))
    offset_t2 = 0.0 if boa_applied_t2 else float(rb_t2.get("offset", 0.0))

    def _run():
        bands_t1, scl_t1, transform, crs = read_aligned_sentinel2_window(
            dir_t1, col_off=col_off, row_off=row_off, size=window_size
        )
        bands_t2, scl_t2, _, _ = read_aligned_sentinel2_window(
            dir_t2, col_off=col_off, row_off=row_off, size=window_size
        )
        cal_t1 = convert_sentinel2_dn_to_reflectance(
            bands_t1["B03"], scale=scale, offset=offset_t1, boa_offset_applied=boa_applied_t1
        )
        cal_t2 = convert_sentinel2_dn_to_reflectance(
            bands_t2["B03"], scale=scale, offset=offset_t2, boa_offset_applied=boa_applied_t2
        )
        metrics, w1, w2, ndvi1, ndvi2, common = compare_bitemporal_observations(
            bands_t1, scl_t1, bands_t2, scl_t2, transform=transform, crs=crs
        )
        return bands_t1, scl_t1, bands_t2, scl_t2, cal_t1, cal_t2, metrics, w1, w2, common, crs

    (
        bands_t1,
        scl_t1,
        bands_t2,
        scl_t2,
        cal_t1,
        cal_t2,
        metrics,
        w1,
        w2,
        common,
        crs,
    ), bench = measure_call(_run)

    # Independent SCL==6 reference evaluations on each date
    ref_t1 = np.full(scl_t1.shape, 255, dtype=np.uint8)
    ref_t2 = np.full(scl_t2.shape, 255, dtype=np.uint8)
    ref_t1[common] = np.where(scl_t1[common] == SCL_WATER_CLASS, 1, 0)
    ref_t2[common] = np.where(scl_t2[common] == SCL_WATER_CLASS, 1, 0)
    eval_t1 = evaluate_binary_mask(w1.mask, ref_t1)
    eval_t2 = evaluate_binary_mask(w2.mask, ref_t2)

    # Visualizations
    rgb1 = np.clip(
        np.stack([bands_t1["B04"], bands_t1["B03"], bands_t1["B02"]]) / 3000.0 * 255.0,
        0,
        255,
    ).astype(np.uint8)
    rgb2 = np.clip(
        np.stack([bands_t2["B04"], bands_t2["B03"], bands_t2["B02"]]) / 3000.0 * 255.0,
        0,
        255,
    ).astype(np.uint8)

    p_rgb1 = save_rgb_quicklook(
        rgb1,
        output_dir / f"{item_t1}_rgb_quicklook.png",
        valid_mask=common,
        title=f"Chilika Lagoon {item_t1} (2024-03-02, Pre-Monsoon)",
    )
    p_rgb2 = save_rgb_quicklook(
        rgb2,
        output_dir / f"{item_t2}_rgb_quicklook.png",
        valid_mask=common,
        title=f"Chilika Lagoon {item_t2} (2024-12-27, Post-Monsoon)",
    )
    p_chg = save_change_map(
        metrics.water_change.change_map,
        output_dir / "chilika_water_change_20240302_to_20241227.png",
        title="Chilika Lagoon Water Change (2024-03-02 -> 2024-12-27)",
    )

    store = ResultsStore(output_dir / "results")
    record = store.save_run(
        "sentinel2-chilika-temporal-2024",
        mode="sentinel2-temporal",
        is_synthetic=False,
        summary={
            "t1_item_id": item_t1,
            "t2_item_id": item_t2,
            "crs": crs,
            "window_dimensions": f"{window_size}x{window_size}",
            "radiometric_scale": scale,
            "t1_boa_offset_applied": boa_applied_t1,
            "t2_boa_offset_applied": boa_applied_t2,
            "t1_b03_negative_boa_fraction": round(cal_t1.negative_reflectance_fraction, 4),
            "t2_b03_negative_boa_fraction": round(cal_t2.negative_reflectance_fraction, 4),
            "common_valid_fraction": round(metrics.common_valid_fraction, 4),
            "water_area_t1_km2": round(metrics.water_area_t1_km2, 4),
            "water_area_t2_km2": round(metrics.water_area_t2_km2, 4),
            "net_water_change_km2": round(metrics.water_change.net_change_km2 or 0.0, 4),
            "water_gain_km2": round(metrics.water_change.water_gain_km2 or 0.0, 4),
            "water_loss_km2": round(metrics.water_change.water_loss_km2 or 0.0, 4),
            "ndvi_mean_t1": round(metrics.ndvi_mean_t1, 4),
            "ndvi_mean_t2": round(metrics.ndvi_mean_t2, 4),
            "ndvi_mean_delta": round(metrics.ndvi_mean_delta, 4),
            "dense_veg_fraction_t1": round(metrics.dense_veg_fraction_t1, 4),
            "dense_veg_fraction_t2": round(metrics.dense_veg_fraction_t2, 4),
            "elapsed_seconds": round(bench.elapsed_seconds, 4),
            "peak_python_memory_mb": round(bench.peak_python_memory_mb, 3),
        },
        metrics={
            "t1_ndwi_vs_scl_iou": round(eval_t1.iou or 0.0, 4),
            "t1_ndwi_vs_scl_f1": round(eval_t1.f1 or 0.0, 4),
            "t2_ndwi_vs_scl_iou": round(eval_t2.iou or 0.0, 4),
            "t2_ndwi_vs_scl_f1": round(eval_t2.f1 or 0.0, 4),
            "temporal_water_agreement_iou": round(metrics.water_change.agreement_metrics.iou or 0.0, 4),
            "temporal_water_kappa": round(metrics.water_change.agreement_metrics.cohens_kappa or 0.0, 4),
            "t1_vs_scl_confusion_tp_fp_fn_tn": [eval_t1.tp, eval_t1.fp, eval_t1.fn, eval_t1.tn],
            "t1_vs_scl_evaluated_excluded": [eval_t1.evaluated_pixels, eval_t1.excluded_pixels],
            "t2_vs_scl_confusion_tp_fp_fn_tn": [eval_t2.tp, eval_t2.fp, eval_t2.fn, eval_t2.tn],
            "t2_vs_scl_evaluated_excluded": [eval_t2.evaluated_pixels, eval_t2.excluded_pixels],
        },
        artifacts=[p_rgb1.name, p_rgb2.name, p_chg.name],
        limitations=[
            "Same-sensor optical temporal experiment (Sentinel-2 L2A -> Sentinel-2 L2A); does NOT establish cross-sensor SAR-optical validation.",
            "Earth Search STAC reports collection license='proprietary', whereas upstream Copernicus Sentinel Data Legal Notice grants free, full, and open access; verify upstream terms before redistribution.",
            "Both STAC manifests report earthsearch:boa_offset_applied=True; metadata-aware conversion (DN * 0.0001) avoids duplicate offset subtraction.",
            "SCL (20m) was upsampled to 10m via nearest-neighbour; SCL==6 agreement is internal Sen2Cor product-level agreement, not independent ground-truth accuracy.",
        ],
    )

    md_path, html_path = write_reports(
        record, output_dir, image_rel_paths=[p_rgb1.name, p_rgb2.name, p_chg.name]
    )
    print(f"Phase 4 temporal validation complete: {html_path} | {md_path}")
    return html_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 4 bi-temporal Sentinel-2 Chilika validation")
    parser.add_argument("--output-dir", default="outputs/pipeline")
    args = parser.parse_args()
    run_phase4_temporal(output_dir=Path(args.output_dir))


if __name__ == "__main__":
    main()
