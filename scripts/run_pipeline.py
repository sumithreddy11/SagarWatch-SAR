"""End-to-end reproducible pipeline runner for SagarWatch-SAR.

Supports two honest, explicitly labeled modes:
  - --mode sar-demo: Deterministic synthetic coastal estuary SAR pair (Phase 1-5 software verification).
  - --mode fixture:  Local verified RGB.byte.tif optical fixture quicklook + integrity verification.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import rasterio

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.change import compute_water_change
from environmental_analysis.land_cover import classify_coastal_land_cover
from environmental_analysis.visualization import (
    save_change_map,
    save_rgb_quicklook,
    save_sar_water_overview,
)
from environmental_analysis.water import classify_water_sar
from evaluation.benchmark import measure_call
from evaluation.metrics import evaluate_binary_mask
from models.segmentation import (
    LogisticWaterSegmenter,
    build_spatial_block_split,
    extract_sar_features,
)
from shared.integrity import verify_file_integrity
from shared.schemas import RasterDatasetMeta


def _make_synthetic_coastal_sar(
    seed: int = 42,
    shape: tuple[int, int] = (180, 240),
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate deterministic coastal estuary SAR dB scenes (t1, t2) with known masks."""

    rng = np.random.default_rng(seed)
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]

    # Curved coastline + expanding tidal lagoon at t2
    coast_t1 = 0.50 * w + 14.0 * np.sin(yy / 22.0)
    coast_t2 = coast_t1 + 9.0

    ref_t1 = (xx < coast_t1).astype(np.uint8)
    ref_t2 = (xx < coast_t2).astype(np.uint8)

    # Typical C-band coastal SAR backscatter contrast (water ~ -19 dB, land ~ -8 dB)
    sar_t1 = np.where(ref_t1 == 1, -19.0, -8.0) + rng.normal(0.0, 1.8, size=shape)
    sar_t2 = np.where(ref_t2 == 1, -19.0, -8.0) + rng.normal(0.0, 1.8, size=shape)

    # Inject explicit NoData corner stripe to verify mask propagation
    sar_t1[:10, :15] = np.nan
    sar_t2[:10, :15] = np.nan
    ref_t1[:10, :15] = 255
    ref_t2[:10, :15] = 255

    return sar_t1, ref_t1, sar_t2, ref_t2


def run_sar_demo(output_dir: Path) -> Path:
    """Run full Phase 1-5 software verification pipeline on synthetic coastal SAR data."""

    output_dir.mkdir(parents=True, exist_ok=True)
    transform = (10.0, 0.0, 300000.0, 0.0, -10.0, 2200000.0)
    crs = "EPSG:32645"

    sar_t1, ref_t1, sar_t2, ref_t2 = _make_synthetic_coastal_sar()

    def _run_analysis():
        w1 = classify_water_sar(sar_t1, units="db", transform=transform, crs=crs)
        w2 = classify_water_sar(sar_t2, units="db", transform=transform, crs=crs)
        change = compute_water_change(w1.mask, w2.mask, transform=transform, crs=crs)
        return w1, w2, change

    (water_t1, water_t2, change), bench = measure_call(_run_analysis)

    baseline_metrics = evaluate_binary_mask(water_t1.mask, ref_t1)

    # Phase 3: Spatial-block ML segmentation & JSON export/reload
    feats_t1, valid_t1 = extract_sar_features(sar_t1, window_size=3)
    split = build_spatial_block_split(
        sar_t1.shape, train_fraction=0.6, val_fraction=0.2, axis="rows"
    )
    model = LogisticWaterSegmenter(threshold=0.5)
    train_stats = model.fit(feats_t1, ref_t1, split.train_mask)
    model_path = model.export_json(output_dir / "water_segmenter_model.json")
    reloaded = LogisticWaterSegmenter.load_json(model_path)
    ml_pred_t1 = reloaded.predict(feats_t1, valid_mask=valid_t1)
    ml_test_metrics = evaluate_binary_mask(
        ml_pred_t1, ref_t1, valid_mask=split.test_mask
    )

    # Quick synthetic land-cover breakdown using placeholder NDVI mask
    synthetic_ndvi = np.where(ref_t1 == 1, -0.2, 0.45)
    land_cover = classify_coastal_land_cover(water_t1.mask, synthetic_ndvi)

    # Visualizations
    overview_png = save_sar_water_overview(
        sar_t1,
        water_t1.mask,
        output_dir / "sar_t1_water_overview.png",
        title="Synthetic Coastal SAR (t1) — Software Verification",
    )
    change_png = save_change_map(
        change.change_map,
        output_dir / "sar_water_change_map.png",
        title="Synthetic Coastal SAR Change (t1 -> t2)",
    )

    store = ResultsStore(output_dir / "results")
    record = store.save_run(
        "sar-software-verification",
        mode="sar-demo",
        is_synthetic=True,
        summary={
            "water_area_t1_km2": round(water_t1.water_area_km2 or 0.0, 4),
            "water_area_t2_km2": round(water_t2.water_area_km2 or 0.0, 4),
            "net_change_km2": round(change.net_change_km2 or 0.0, 4),
            "water_gain_km2": round(change.water_gain_km2 or 0.0, 4),
            "water_loss_km2": round(change.water_loss_km2 or 0.0, 4),
            "otsu_threshold_t1_db": round(water_t1.threshold_used, 3),
            "valid_overlap_fraction": round(change.valid_overlap_fraction, 4),
            "elapsed_seconds": round(bench.elapsed_seconds, 4),
            "peak_python_memory_mb": round(bench.peak_python_memory_mb, 3),
            "land_cover_water_fraction": round(land_cover.class_fractions["surface_water"], 4),
        },
        metrics={
            "otsu_baseline_iou": round(baseline_metrics.iou or 0.0, 4),
            "otsu_baseline_dice": round(baseline_metrics.dice or 0.0, 4),
            "otsu_baseline_f1": round(baseline_metrics.f1 or 0.0, 4),
            "otsu_baseline_kappa": round(baseline_metrics.cohens_kappa or 0.0, 4),
            "ml_test_block_iou": round(ml_test_metrics.iou or 0.0, 4),
            "ml_test_block_f1": round(ml_test_metrics.f1 or 0.0, 4),
            "ml_train_bce_loss": round(train_stats["train_bce_loss"], 4),
        },
        artifacts=[
            str(model_path.name),
            str(overview_png.name),
            str(change_png.name),
        ],
        limitations=[
            "Uses deterministic synthetic coastal SAR arrays for end-to-end software verification only.",
            "Does NOT represent real Sentinel-1 accuracy or satisfy scientific phase exit gates.",
            "Real Sentinel-1 GRD scene acquisition under data/raw/environmental/ remains pending.",
        ],
    )

    md_path, html_path = write_reports(
        record,
        output_dir,
        image_rel_paths=[overview_png.name, change_png.name],
    )
    print(f"SAR software verification complete: {html_path} | {md_path}")
    return html_path


def run_fixture(output_dir: Path) -> Path:
    """Validate and visualize the real local RGB.byte.tif integration fixture."""

    manifest_path = Path("data/manifests/rgb_byte_fixture.json")
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    meta = RasterDatasetMeta.model_validate(raw)
    integrity = verify_file_integrity(meta.source_path, meta.provenance.sha256)
    if not integrity.matches:
        raise RuntimeError(f"Fixture integrity check failed: {integrity.reason}")

    with rasterio.open(meta.source_path) as src:
        rgb = src.read(masked=True)
        valid_mask = ~np.any(np.ma.getmaskarray(rgb), axis=0)

    png_path = save_rgb_quicklook(
        np.ma.filled(rgb, 0),
        output_dir / "rgb_fixture_quicklook.png",
        valid_mask=valid_mask,
        title="RGB.byte.tif Software Integration Fixture (EPSG:32618)",
    )
    store = ResultsStore(output_dir / "results")
    record = store.save_run(
        "rgb-fixture-check",
        mode="fixture",
        is_synthetic=False,
        summary={
            "dataset_id": meta.dataset_id,
            "sha256_matches": integrity.matches,
            "size_bytes": integrity.size_bytes,
            "crs": meta.crs,
            "dimensions": f"{meta.width_px}x{meta.height_px}",
        },
        metrics={"valid_pixel_fraction": round(float(valid_mask.mean()), 4)},
        artifacts=[png_path.name],
        limitations=meta.provenance.limitations,
    )
    md_path, html_path = write_reports(
        record, output_dir, image_rel_paths=[png_path.name]
    )
    print(f"Fixture verification complete: {html_path} | {md_path}")
    return html_path


def main() -> None:
    parser = argparse.ArgumentParser(description="SagarWatch-SAR reproducible pipeline")
    parser.add_argument(
        "--mode",
        choices=["sar-demo", "fixture", "all"],
        default="all",
        help="Pipeline mode to execute",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs/pipeline",
        help="Directory for generated reports and visualizations",
    )
    args = parser.parse_args()
    out = Path(args.output_dir)

    if args.mode in ("sar-demo", "all"):
        run_sar_demo(out)
    if args.mode in ("fixture", "all"):
        run_fixture(out)


if __name__ == "__main__":
    main()
