"""Task 1 & 3: Train ML on March 2024 Sentinel-2, evaluate frozen model on December 2024."""

import json
from pathlib import Path

import numpy as np

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.temporal import (
    SCL_INVALID_CLASSES,
    SCL_WATER_CLASS,
    convert_sentinel2_dn_to_reflectance,
    read_aligned_sentinel2_window,
)
from environmental_analysis.vegetation import compute_ndvi
from environmental_analysis.water import classify_water_optical
from evaluation.metrics import evaluate_binary_mask
from models.segmentation import LogisticWaterSegmenter, build_spatial_block_split


def _extract_calibrated_features(
    scene_dir: Path,
    stac_path: Path,
    *,
    col_off: int = 7168,
    row_off: int = 6144,
    size: int = 2048,
):
    stac = json.loads(stac_path.read_text(encoding="utf-8"))
    boa_applied = stac["properties"].get("earthsearch:boa_offset_applied")
    bands_dn, scl, transform, crs = read_aligned_sentinel2_window(
        scene_dir, col_off=col_off, row_off=row_off, size=size
    )

    asset_map = {"B03": "green", "B04": "red", "B08": "nir"}
    refl: dict[str, np.ndarray] = {}
    valid = ~np.isin(scl, SCL_INVALID_CLASSES)
    for code, asset_key in asset_map.items():
        rb = stac["assets"][asset_key]["raster:bands"][0]
        scale = float(rb.get("scale", 0.0001))
        offset = 0.0 if boa_applied else float(rb.get("offset", 0.0))
        cal = convert_sentinel2_dn_to_reflectance(
            bands_dn[code],
            scale=scale,
            offset=offset,
            boa_offset_applied=boa_applied,
            valid_mask=valid,
        )
        refl[code] = cal.reflectance
        valid &= cal.valid_mask

    ndwi, opt_water = classify_water_optical(
        refl["B03"],
        refl["B08"],
        index_name="ndwi",
        threshold=0.0,
        valid_mask=valid,
        transform=transform,
        crs=crs,
    )
    ndvi = compute_ndvi(refl["B08"], refl["B04"], valid_mask=valid)
    valid_feat = valid & np.isfinite(ndwi) & np.isfinite(ndvi.index)
    features = np.stack(
        [
            np.where(valid_feat, ndwi, 0.0),
            np.where(valid_feat, ndvi.index, 0.0),
            np.where(valid_feat, refl["B03"], 0.0),
            np.where(valid_feat, refl["B08"], 0.0),
        ],
        axis=-1,
    )
    scl_pseudo = np.full(scl.shape, 255, dtype=np.uint8)
    scl_pseudo[valid_feat] = np.where(scl[valid_feat] == SCL_WATER_CLASS, 1, 0)
    return features, valid_feat, opt_water, scl_pseudo


def main() -> None:
    raw_root = Path("data/raw/environmental")
    manifest_root = Path("data/manifests")
    out_dir = Path("outputs/pipeline")
    evidence_dir = Path("docs/evidence")
    evidence_dir.mkdir(parents=True, exist_ok=True)

    t1_id = "S2A_45QTB_20240302_0_L2A"
    t2_id = "S2A_45QTB_20241227_0_L2A"

    f_t1, v_t1, _, pseudo_t1 = _extract_calibrated_features(
        raw_root / t1_id, manifest_root / f"{t1_id}_stac.json"
    )
    f_t2, v_t2, opt_t2, pseudo_t2 = _extract_calibrated_features(
        raw_root / t2_id, manifest_root / f"{t2_id}_stac.json"
    )

    # Train on March 2024 spatial train block (60%), validate on March val block (20%) without tuning on Dec
    split_t1 = build_spatial_block_split(pseudo_t1.shape, train_fraction=0.6, val_fraction=0.2, axis="rows")
    model = LogisticWaterSegmenter(threshold=0.5)
    train_stats = model.fit(f_t1, pseudo_t1, split_t1.train_mask)

    pred_t1_val = model.predict(f_t1, valid_mask=v_t1)
    val_t1_eval = evaluate_binary_mask(pred_t1_val, pseudo_t1, valid_mask=split_t1.val_mask)

    model_path = out_dir / "chilika_s2_march2024_segmenter.json"
    model.export_json(model_path)
    reloaded = LogisticWaterSegmenter.load_json(model_path)

    pred_t2_orig = model.predict(f_t2, valid_mask=v_t2)
    pred_t2_reloaded = reloaded.predict(f_t2, valid_mask=v_t2)
    reload_exact_match = bool(np.array_equal(pred_t2_orig, pred_t2_reloaded))

    # Compare Classical NDWI vs Frozen ML on identical December 2024 pixels against SCL==6 pseudo-labels
    ndwi_eval = evaluate_binary_mask(opt_t2.mask, pseudo_t2, valid_mask=v_t2)
    ml_eval = evaluate_binary_mask(pred_t2_reloaded, pseudo_t2, valid_mask=v_t2)

    evidence = {
        "experiment": "cross_date_ml_evaluation",
        "train_scene": t1_id,
        "test_scene": t2_id,
        "reference_label_type": "SCL==6_pseudo_label_NOT_ground_truth",
        "reload_prediction_exact_match": reload_exact_match,
        "train_stats": train_stats,
        "march_val_partition_vs_scl_pseudo": {
            "iou": round(val_t1_eval.iou or 0.0, 4),
            "f1": round(val_t1_eval.f1 or 0.0, 4),
            "confusion_tp_fp_fn_tn": [val_t1_eval.tp, val_t1_eval.fp, val_t1_eval.fn, val_t1_eval.tn],
            "evaluated_pixels": val_t1_eval.evaluated_pixels,
            "excluded_pixels": val_t1_eval.excluded_pixels,
        },
        "test_classical_ndwi_vs_scl_pseudo": {
            "iou": round(ndwi_eval.iou or 0.0, 4),
            "f1": round(ndwi_eval.f1 or 0.0, 4),
            "confusion_tp_fp_fn_tn": [ndwi_eval.tp, ndwi_eval.fp, ndwi_eval.fn, ndwi_eval.tn],
            "evaluated_pixels": ndwi_eval.evaluated_pixels,
            "excluded_pixels": ndwi_eval.excluded_pixels,
        },
        "test_frozen_ml_vs_scl_pseudo": {
            "iou": round(ml_eval.iou or 0.0, 4),
            "f1": round(ml_eval.f1 or 0.0, 4),
            "confusion_tp_fp_fn_tn": [ml_eval.tp, ml_eval.fp, ml_eval.fn, ml_eval.tn],
            "evaluated_pixels": ml_eval.evaluated_pixels,
            "excluded_pixels": ml_eval.excluded_pixels,
        },
    }
    (evidence_dir / "ml_cross_date_eval.json").write_text(
        json.dumps(evidence, indent=2), encoding="utf-8"
    )

    store = ResultsStore(out_dir / "results")
    record = store.save_run(
        "chilika-ml-cross-date-2024",
        mode="ml-cross-date-eval",
        is_synthetic=False,
        summary={
            "train_scene": t1_id,
            "test_scene": t2_id,
            "reload_prediction_exact_match": reload_exact_match,
            "evaluated_pixels": ml_eval.evaluated_pixels,
            "excluded_pixels": ml_eval.excluded_pixels,
        },
        metrics={
            "ndwi_vs_scl_pseudo_iou": round(ndwi_eval.iou or 0.0, 4),
            "ndwi_vs_scl_pseudo_f1": round(ndwi_eval.f1 or 0.0, 4),
            "ml_vs_scl_pseudo_iou": round(ml_eval.iou or 0.0, 4),
            "ml_vs_scl_pseudo_f1": round(ml_eval.f1 or 0.0, 4),
        },
        limitations=[
            "SCL==6 labels are Sen2Cor pseudo-labels, NOT independent ground-truth accuracy.",
            "No 2024-matched independent ground-truth reference dataset (e.g., 2024 field survey or 2024 JRC/WorldCover) is available locally.",
        ],
    )
    write_reports(record, out_dir)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
