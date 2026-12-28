"""Surface water extent classification for SAR and optical imagery."""

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np
from rasterio.crs import CRS
from skimage.filters import threshold_otsu


EPSILON = 1e-12


@dataclass(frozen=True)
class WaterMaskResult:
    """Classified surface water mask with explicit valid-data coverage."""

    mask: np.ndarray  # uint8: 1 = water, 0 = non-water, 255 = nodata/masked
    valid_mask: np.ndarray  # bool: True where pixel observation is valid
    threshold_used: float
    method: str
    water_pixels: int
    non_water_pixels: int
    masked_pixels: int
    water_fraction: float | None
    water_area_km2: float | None
    pixel_area_m2: float | None


def _compute_pixel_area_m2(
    transform: tuple[float, float, float, float, float, float] | None,
    crs: str | CRS | None,
) -> float | None:
    """Compute pixel area in square meters only for projected metric CRS."""

    if transform is None or crs is None:
        return None
    parsed_crs = CRS.from_user_input(crs)
    if not parsed_crs.is_projected:
        raise ValueError(
            "CRS must be projected (metric units) to compute pixel area in m^2"
        )
    a, b, _, d, e, _ = transform
    det = abs(a * e - b * d)
    if not math.isfinite(det) or det <= 0.0:
        raise ValueError("Affine transform determinant must be positive and finite")
    return float(det)


def _summarize_water_mask(
    is_water: np.ndarray,
    valid_mask: np.ndarray,
    threshold_used: float,
    method: str,
    transform: tuple[float, float, float, float, float, float] | None = None,
    crs: str | CRS | None = None,
) -> WaterMaskResult:
    out = np.full(is_water.shape, 255, dtype=np.uint8)
    out[valid_mask & ~is_water] = 0
    out[valid_mask & is_water] = 1

    water_px = int(np.count_nonzero(out == 1))
    non_water_px = int(np.count_nonzero(out == 0))
    masked_px = int(np.count_nonzero(out == 255))
    valid_total = water_px + non_water_px
    water_fraction = (water_px / valid_total) if valid_total > 0 else None

    pixel_area_m2 = _compute_pixel_area_m2(transform, crs)
    water_area_km2 = (
        (water_px * pixel_area_m2) / 1_000_000.0
        if pixel_area_m2 is not None
        else None
    )

    return WaterMaskResult(
        mask=out,
        valid_mask=valid_mask.astype(bool, copy=True),
        threshold_used=float(threshold_used),
        method=method,
        water_pixels=water_px,
        non_water_pixels=non_water_px,
        masked_pixels=masked_px,
        water_fraction=water_fraction,
        water_area_km2=water_area_km2,
        pixel_area_m2=pixel_area_m2,
    )


def classify_water_sar(
    backscatter: np.ndarray,
    *,
    units: Literal["db", "linear"] = "db",
    valid_mask: np.ndarray | None = None,
    threshold_db: float | None = None,
    transform: tuple[float, float, float, float, float, float] | None = None,
    crs: str | CRS | None = None,
) -> WaterMaskResult:
    """Classify surface water from single-band SAR backscatter (low backscatter = water).

    Uses explicit threshold_db if provided; otherwise computes Otsu threshold
    on valid finite dB pixels.
    """

    arr = np.asarray(backscatter, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D SAR raster band, got shape {arr.shape}")

    valid = np.isfinite(arr)
    if valid_mask is not None:
        if valid_mask.shape != arr.shape:
            raise ValueError("valid_mask shape must match raster shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    if units == "linear":
        valid &= arr >= 0.0
        db_arr = np.full_like(arr, np.nan, dtype=np.float64)
        db_arr[valid] = 10.0 * np.log10(np.maximum(arr[valid], EPSILON))
    elif units == "db":
        db_arr = arr
    else:
        raise ValueError(f"Unsupported SAR units: {units!r}")

    valid_values = db_arr[valid]
    if valid_values.size == 0:
        raise ValueError("No valid SAR pixels available for water classification")

    if threshold_db is None:
        if float(np.ptp(valid_values)) == 0.0:
            raise ValueError(
                "Cannot compute Otsu threshold on constant SAR raster; supply threshold_db"
            )
        chosen_threshold = float(threshold_otsu(valid_values))
        method = "sar_otsu_db"
    else:
        if not math.isfinite(threshold_db):
            raise ValueError("threshold_db must be finite")
        chosen_threshold = float(threshold_db)
        method = "sar_fixed_threshold_db"

    is_water = np.zeros(arr.shape, dtype=bool)
    is_water[valid] = db_arr[valid] <= chosen_threshold

    return _summarize_water_mask(
        is_water=is_water,
        valid_mask=valid,
        threshold_used=chosen_threshold,
        method=method,
        transform=transform,
        crs=crs,
    )


def compute_normalized_difference(
    band_a: np.ndarray,
    band_b: np.ndarray,
    *,
    valid_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute (band_a - band_b) / (band_a + band_b) safely with masking."""

    a = np.asarray(band_a, dtype=np.float64)
    b = np.asarray(band_b, dtype=np.float64)
    if a.ndim != 2 or b.shape != a.shape:
        raise ValueError("Input bands must be 2D arrays with identical shapes")

    denom = a + b
    valid = np.isfinite(a) & np.isfinite(b) & (np.abs(denom) > EPSILON)
    if valid_mask is not None:
        if valid_mask.shape != a.shape:
            raise ValueError("valid_mask shape must match input band shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    index = np.full(a.shape, np.nan, dtype=np.float64)
    index[valid] = (a[valid] - b[valid]) / denom[valid]
    return index, valid


def classify_water_optical(
    green: np.ndarray,
    nir_or_swir: np.ndarray,
    *,
    index_name: Literal["ndwi", "mndwi"] = "ndwi",
    threshold: float = 0.0,
    valid_mask: np.ndarray | None = None,
    transform: tuple[float, float, float, float, float, float] | None = None,
    crs: str | CRS | None = None,
) -> tuple[np.ndarray, WaterMaskResult]:
    """Classify surface water from optical bands via NDWI or MNDWI."""

    if not math.isfinite(threshold) or not (-1.0 <= threshold <= 1.0):
        raise ValueError("Optical water index threshold must be in [-1.0, 1.0]")

    index, valid = compute_normalized_difference(
        green, nir_or_swir, valid_mask=valid_mask
    )
    if not np.any(valid):
        raise ValueError("No valid optical pixels available for water classification")

    is_water = np.zeros(index.shape, dtype=bool)
    is_water[valid] = index[valid] > threshold

    result = _summarize_water_mask(
        is_water=is_water,
        valid_mask=valid,
        threshold_used=threshold,
        method=f"optical_{index_name}",
        transform=transform,
        crs=crs,
    )
    return index, result
