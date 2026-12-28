"""Phase 4 multi-temporal Sentinel-2 L2A alignment, calibration, and change helpers."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.windows import Window

from environmental_analysis.change import WaterChangeResult, compute_water_change, validate_spatial_compatibility
from environmental_analysis.vegetation import VegetationIndexResult, compute_ndvi
from environmental_analysis.water import WaterMaskResult, classify_water_optical


# Sentinel-2 L2A Scene Classification Layer (SCL) invalid/cloud classes:
# 0=NoData, 1=Saturated/Defective, 3=Cloud Shadow, 8=Cloud Medium Prob,
# 9=Cloud High Prob, 10=Thin Cirrus
SCL_INVALID_CLASSES = (0, 1, 3, 8, 9, 10)
SCL_WATER_CLASS = 6


@dataclass(frozen=True)
class RadiometricCalibrationResult:
    """Calibrated surface reflectance array and atmospheric over-correction stats."""

    reflectance: np.ndarray  # float64, NaN where masked
    valid_mask: np.ndarray
    negative_reflectance_pixels: int
    negative_reflectance_fraction: float


@dataclass(frozen=True)
class BiTemporalMetrics:
    """Quantified water extent and vegetation coverage comparison across two dates."""

    water_area_t1_km2: float
    water_area_t2_km2: float
    water_fraction_t1: float
    water_fraction_t2: float
    ndvi_mean_t1: float
    ndvi_mean_t2: float
    ndvi_mean_delta: float
    dense_veg_fraction_t1: float
    dense_veg_fraction_t2: float
    sparse_veg_fraction_t1: float
    sparse_veg_fraction_t2: float
    common_valid_pixels: int
    common_valid_fraction: float
    water_change: WaterChangeResult


def apply_radiometric_calibration(
    dn: np.ndarray,
    *,
    scale: float = 0.0001,
    offset: float = -0.1,
    valid_mask: np.ndarray | None = None,
) -> RadiometricCalibrationResult:
    """Convert Sentinel-2 L2A integer DN to calibrated surface reflectance."""

    arr = np.asarray(dn, dtype=np.float64)
    valid = np.isfinite(arr) & (arr > 0)
    if valid_mask is not None:
        if valid_mask.shape != arr.shape:
            raise ValueError("valid_mask shape must match DN array shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    reflectance = np.full(arr.shape, np.nan, dtype=np.float64)
    reflectance[valid] = arr[valid] * scale + offset

    neg_px = int(np.count_nonzero(valid & (reflectance < 0.0)))
    valid_px = int(np.count_nonzero(valid))
    neg_frac = (neg_px / valid_px) if valid_px > 0 else 0.0

    return RadiometricCalibrationResult(
        reflectance=reflectance,
        valid_mask=valid,
        negative_reflectance_pixels=neg_px,
        negative_reflectance_fraction=neg_frac,
    )


def build_common_clear_mask(
    scl_t1: np.ndarray,
    scl_t2: np.ndarray,
    *,
    valid_t1: np.ndarray | None = None,
    valid_t2: np.ndarray | None = None,
) -> np.ndarray:
    """Intersect clear-sky valid masks from two aligned SCL arrays."""

    s1 = np.asarray(scl_t1)
    s2 = np.asarray(scl_t2)
    if s1.ndim != 2 or s2.shape != s1.shape:
        raise ValueError("scl_t1 and scl_t2 must be 2D arrays with identical shapes")

    clear_1 = ~np.isin(s1, SCL_INVALID_CLASSES)
    clear_2 = ~np.isin(s2, SCL_INVALID_CLASSES)
    common = clear_1 & clear_2

    if valid_t1 is not None:
        common &= np.asarray(valid_t1, dtype=bool)
    if valid_t2 is not None:
        common &= np.asarray(valid_t2, dtype=bool)

    return common


def verify_raster_pair_alignment(path_a: Path, path_b: Path) -> tuple[str, tuple[float, ...]]:
    """Verify two GeoTIFF files share shape, CRS, and affine transform."""

    with rasterio.open(path_a) as src_a, rasterio.open(path_b) as src_b:
        t_a = tuple(float(x) for x in src_a.transform[:6])
        t_b = tuple(float(x) for x in src_b.transform[:6])
        crs_a = src_a.crs.to_string()
        crs_b = src_b.crs.to_string()
        validate_spatial_compatibility(
            (src_a.height, src_a.width),
            crs_a,
            t_a,
            (src_b.height, src_b.width),
            crs_b,
            t_b,
        )
        return crs_a, t_a


def read_aligned_sentinel2_window(
    scene_dir: Path,
    *,
    col_off: int,
    row_off: int,
    size: int,
) -> tuple[dict[str, np.ndarray], np.ndarray, tuple[float, float, float, float, float, float], str]:
    """Read B02/B03/B04/B08 (10 m) and nearest-neighbour resampled SCL (20 m -> 10 m)."""

    win_10m = Window(col_off, row_off, size, size)
    win_20m = Window(col_off // 2, row_off // 2, size // 2, size // 2)

    bands: dict[str, np.ndarray] = {}
    for code in ("B02", "B03", "B04", "B08"):
        with rasterio.open(scene_dir / f"{code}.tif") as src:
            bands[code] = src.read(1, window=win_10m).astype(np.float64)
            if code == "B03":
                wt = src.window_transform(win_10m)
                transform_tuple = (
                    float(wt.a),
                    float(wt.b),
                    float(wt.c),
                    float(wt.d),
                    float(wt.e),
                    float(wt.f),
                )
                crs_str = src.crs.to_string()

    with rasterio.open(scene_dir / "SCL.tif") as s_scl:
        scl = s_scl.read(
            1,
            window=win_20m,
            out_shape=(size, size),
            resampling=Resampling.nearest,
        )

    return bands, scl, transform_tuple, crs_str


def compare_bitemporal_observations(
    bands_t1: dict[str, np.ndarray],
    scl_t1: np.ndarray,
    bands_t2: dict[str, np.ndarray],
    scl_t2: np.ndarray,
    *,
    transform: tuple[float, float, float, float, float, float],
    crs: str,
) -> tuple[
    BiTemporalMetrics,
    WaterMaskResult,
    WaterMaskResult,
    VegetationIndexResult,
    VegetationIndexResult,
    np.ndarray,
]:
    """Compute common-masked NDWI water, NDVI vegetation, and temporal water change."""

    valid_dn_1 = (bands_t1["B02"] > 0) & (bands_t1["B03"] > 0) & (bands_t1["B04"] > 0) & (bands_t1["B08"] > 0)
    valid_dn_2 = (bands_t2["B02"] > 0) & (bands_t2["B03"] > 0) & (bands_t2["B04"] > 0) & (bands_t2["B08"] > 0)
    common_mask = build_common_clear_mask(
        scl_t1, scl_t2, valid_t1=valid_dn_1, valid_t2=valid_dn_2
    )

    # Note: Sentinel-2 L2A PB 04.00+ encodes BOA_reflectance = DN * 0.0001 - 0.1.
    # Raw DN preserves the +0.1 offset so denominators stay strictly positive over dark water,
    # avoiding sign-inversion artifacts when BOA reflectance is slightly negative.
    _, water_t1 = classify_water_optical(
        bands_t1["B03"],
        bands_t1["B08"],
        index_name="ndwi",
        threshold=0.0,
        valid_mask=common_mask,
        transform=transform,
        crs=crs,
    )
    _, water_t2 = classify_water_optical(
        bands_t2["B03"],
        bands_t2["B08"],
        index_name="ndwi",
        threshold=0.0,
        valid_mask=common_mask,
        transform=transform,
        crs=crs,
    )

    ndvi_t1 = compute_ndvi(bands_t1["B08"], bands_t1["B04"], valid_mask=common_mask)
    ndvi_t2 = compute_ndvi(bands_t2["B08"], bands_t2["B04"], valid_mask=common_mask)

    change = compute_water_change(
        water_t1.mask, water_t2.mask, transform=transform, crs=crs
    )

    common_px = int(np.count_nonzero(common_mask))
    common_frac = common_px / common_mask.size if common_mask.size > 0 else 0.0

    metrics = BiTemporalMetrics(
        water_area_t1_km2=water_t1.water_area_km2 or 0.0,
        water_area_t2_km2=water_t2.water_area_km2 or 0.0,
        water_fraction_t1=water_t1.water_fraction or 0.0,
        water_fraction_t2=water_t2.water_fraction or 0.0,
        ndvi_mean_t1=ndvi_t1.mean_value or 0.0,
        ndvi_mean_t2=ndvi_t2.mean_value or 0.0,
        ndvi_mean_delta=(ndvi_t2.mean_value or 0.0) - (ndvi_t1.mean_value or 0.0),
        dense_veg_fraction_t1=ndvi_t1.dense_vegetation_fraction or 0.0,
        dense_veg_fraction_t2=ndvi_t2.dense_vegetation_fraction or 0.0,
        sparse_veg_fraction_t1=ndvi_t1.sparse_vegetation_fraction or 0.0,
        sparse_veg_fraction_t2=ndvi_t2.sparse_vegetation_fraction or 0.0,
        common_valid_pixels=common_px,
        common_valid_fraction=common_frac,
        water_change=change,
    )
    return metrics, water_t1, water_t2, ndvi_t1, ndvi_t2, common_mask


@dataclass(frozen=True)
class ReflectanceSensitivityResult:
    """Comparison of DN-based NDWI baseline vs calibrated BOA reflectance modes."""

    dn_water_area_km2: float
    clipped_boa_water_area_km2: float
    clipped_boa_valid_pixels: int
    clipped_boa_zero_denom_pixels: int
    clipped_vs_dn_iou: float | None
    unclipped_boa_water_area_km2: float
    unclipped_vs_dn_iou: float | None


def convert_sentinel2_dn_to_reflectance(
    dn: np.ndarray,
    *,
    scale: float = 0.0001,
    offset: float = 0.0,
    boa_offset_applied: bool | None = None,
    valid_mask: np.ndarray | None = None,
) -> RadiometricCalibrationResult:
    """Metadata-aware Sentinel-2 L2A DN-to-reflectance conversion.

    Prevents duplicate BOA offset application when earthsearch:boa_offset_applied=True.
    """

    if boa_offset_applied is None:
        raise ValueError(
            "Missing radiometric metadata: boa_offset_applied must be explicitly specified"
        )
    if boa_offset_applied and offset != 0.0:
        raise ValueError(
            f"Conflicting radiometric metadata: boa_offset_applied=True with non-zero offset={offset}"
        )

    effective_offset = 0.0 if boa_offset_applied else offset
    return apply_radiometric_calibration(
        dn,
        scale=scale,
        offset=effective_offset,
        valid_mask=valid_mask,
    )


def run_reflectance_sensitivity_analysis(
    b03_dn: np.ndarray,
    b08_dn: np.ndarray,
    *,
    valid_mask: np.ndarray,
    scale: float = 0.0001,
    offset: float = 0.0,
    boa_offset_applied: bool | None = True,
    transform: tuple[float, float, float, float, float, float],
    crs: str,
) -> ReflectanceSensitivityResult:
    """Compare DN-baseline NDWI against metadata-aware BOA reflectance NDWI."""

    from evaluation.metrics import evaluate_binary_mask

    _, dn_water = classify_water_optical(
        b03_dn,
        b08_dn,
        index_name="ndwi",
        threshold=0.0,
        valid_mask=valid_mask,
        transform=transform,
        crs=crs,
    )

    b03_boa = convert_sentinel2_dn_to_reflectance(
        b03_dn,
        scale=scale,
        offset=offset,
        boa_offset_applied=boa_offset_applied,
        valid_mask=valid_mask,
    ).reflectance
    b08_boa = convert_sentinel2_dn_to_reflectance(
        b08_dn,
        scale=scale,
        offset=offset,
        boa_offset_applied=boa_offset_applied,
        valid_mask=valid_mask,
    ).reflectance

    b03_clip = np.clip(b03_boa, 0.0, 1.0)
    b08_clip = np.clip(b08_boa, 0.0, 1.0)
    _, clip_water = classify_water_optical(
        b03_clip,
        b08_clip,
        index_name="ndwi",
        threshold=0.0,
        valid_mask=valid_mask,
        transform=transform,
        crs=crs,
    )
    clip_vs_dn = evaluate_binary_mask(clip_water.mask, dn_water.mask)

    _, unclip_water = classify_water_optical(
        b03_boa,
        b08_boa,
        index_name="ndwi",
        threshold=0.0,
        valid_mask=valid_mask,
        transform=transform,
        crs=crs,
    )
    unclip_vs_dn = evaluate_binary_mask(unclip_water.mask, dn_water.mask)

    valid_total = int(np.count_nonzero(valid_mask))
    clip_valid_px = clip_water.water_pixels + clip_water.non_water_pixels

    return ReflectanceSensitivityResult(
        dn_water_area_km2=dn_water.water_area_km2 or 0.0,
        clipped_boa_water_area_km2=clip_water.water_area_km2 or 0.0,
        clipped_boa_valid_pixels=clip_valid_px,
        clipped_boa_zero_denom_pixels=valid_total - clip_valid_px,
        clipped_vs_dn_iou=clip_vs_dn.iou,
        unclipped_boa_water_area_km2=unclip_water.water_area_km2 or 0.0,
        unclipped_vs_dn_iou=unclip_vs_dn.iou,
    )
