"""Run Sentinel-2 BOA reflectance sensitivity analysis on Chilika Lagoon dates."""

import json
from pathlib import Path

from api.reporting import write_reports
from api.store import ResultsStore
from environmental_analysis.temporal import (
    build_common_clear_mask,
    read_aligned_sentinel2_window,
    run_reflectance_sensitivity_analysis,
)


def main() -> None:
    raw_root = Path("data/raw/environmental")
    manifest_root = Path("data/manifests")
    out_dir = Path("outputs/pipeline")
    t1_id = "S2A_45QTB_20240302_0_L2A"
    t2_id = "S2A_45QTB_20241227_0_L2A"

    stac1 = json.loads((manifest_root / f"{t1_id}_stac.json").read_text(encoding="utf-8"))
    stac2 = json.loads((manifest_root / f"{t2_id}_stac.json").read_text(encoding="utf-8"))
    boa1 = stac1["properties"].get("earthsearch:boa_offset_applied")
    boa2 = stac2["properties"].get("earthsearch:boa_offset_applied")
    scale1 = float(stac1["assets"]["green"]["raster:bands"][0].get("scale", 0.0001))
    scale2 = float(stac2["assets"]["green"]["raster:bands"][0].get("scale", 0.0001))

    b1, scl1, transform, crs = read_aligned_sentinel2_window(
        raw_root / t1_id, col_off=7168, row_off=6144, size=2048
    )
    b2, scl2, _, _ = read_aligned_sentinel2_window(
        raw_root / t2_id, col_off=7168, row_off=6144, size=2048
    )
    v1 = (b1["B03"] > 0) & (b1["B08"] > 0)
    v2 = (b2["B03"] > 0) & (b2["B08"] > 0)
    common = build_common_clear_mask(scl1, scl2, valid_t1=v1, valid_t2=v2)

    s1 = run_reflectance_sensitivity_analysis(
        b1["B03"],
        b1["B08"],
        valid_mask=common,
        scale=scale1,
        offset=0.0 if boa1 else float(stac1["assets"]["green"]["raster:bands"][0].get("offset", 0.0)),
        boa_offset_applied=boa1,
        transform=transform,
        crs=crs,
    )
    s2 = run_reflectance_sensitivity_analysis(
        b2["B03"],
        b2["B08"],
        valid_mask=common,
        scale=scale2,
        offset=0.0 if boa2 else float(stac2["assets"]["green"]["raster:bands"][0].get("offset", 0.0)),
        boa_offset_applied=boa2,
        transform=transform,
        crs=crs,
    )

    store = ResultsStore(out_dir / "results")
    record = store.save_run(
        "sentinel2-chilika-reflectance-sensitivity",
        mode="reflectance-sensitivity",
        is_synthetic=False,
        summary={
            "t1_dn_water_area_km2": round(s1.dn_water_area_km2, 4),
            "t1_clipped_boa_water_area_km2": round(s1.clipped_boa_water_area_km2, 4),
            "t1_clipped_boa_zero_denom_pixels": s1.clipped_boa_zero_denom_pixels,
            "t1_unclipped_boa_water_area_km2": round(s1.unclipped_boa_water_area_km2, 4),
            "t2_dn_water_area_km2": round(s2.dn_water_area_km2, 4),
            "t2_clipped_boa_water_area_km2": round(s2.clipped_boa_water_area_km2, 4),
            "t2_clipped_boa_zero_denom_pixels": s2.clipped_boa_zero_denom_pixels,
            "t2_unclipped_boa_water_area_km2": round(s2.unclipped_boa_water_area_km2, 4),
        },
        metrics={
            "t1_clipped_vs_dn_iou": round(s1.clipped_vs_dn_iou or 0.0, 4),
            "t1_unclipped_vs_dn_iou": round(s1.unclipped_vs_dn_iou or 0.0, 4),
            "t2_clipped_vs_dn_iou": round(s2.clipped_vs_dn_iou or 0.0, 4),
            "t2_unclipped_vs_dn_iou": round(s2.unclipped_vs_dn_iou or 0.0, 4),
        },
        limitations=[
            "SCL==6 agreement reported elsewhere is internal Sen2Cor product-level agreement, NOT independent ground-truth scientific accuracy.",
            "Sentinel-1 GRD archive on Earth Search STAC (s3://sentinel-s1-l1c) is AWS Requester-Pays; cross-sensor SAR-optical validation remains blocked without AWS credentials or Copernicus access.",
        ],
    )
    md_path, html_path = write_reports(record, out_dir)
    print(f"Sensitivity report written: {html_path} | {md_path}")


if __name__ == "__main__":
    main()
