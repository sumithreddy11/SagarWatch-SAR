"""Multi-sensor spatial compatibility validation and temporal change analysis."""

import math
from dataclasses import dataclass

import numpy as np
from rasterio.crs import CRS

from evaluation.metrics import BinaryClassificationMetrics, evaluate_binary_mask


CHANGE_PERSISTENT_NON_WATER = 0
CHANGE_PERSISTENT_WATER = 1
CHANGE_WATER_GAIN = 2
CHANGE_WATER_LOSS = 3
CHANGE_NODATA = 255


@dataclass(frozen=True)
class WaterChangeResult:
    """Temporal comparison of two spatially compatible surface water masks."""

    change_map: np.ndarray  # uint8 change codes
    persistent_water_pixels: int
    persistent_non_water_pixels: int
    water_gain_pixels: int
    water_loss_pixels: int
    masked_pixels: int
    valid_overlap_fraction: float
    net_change_pixels: int
    net_change_km2: float | None
    water_gain_km2: float | None
    water_loss_km2: float | None
    agreement_metrics: BinaryClassificationMetrics


def validate_spatial_compatibility(
    shape_a: tuple[int, int],
    crs_a: str | CRS,
    transform_a: tuple[float, float, float, float, float, float],
    shape_b: tuple[int, int],
    crs_b: str | CRS,
    transform_b: tuple[float, float, float, float, float, float],
    *,
    transform_tolerance: float = 1e-6,
) -> None:
    """Raise ValueError unless two rasters share shape, CRS, and affine transform."""

    if shape_a != shape_b:
        raise ValueError(f"Raster shapes do not match: {shape_a} vs {shape_b}")
    if CRS.from_user_input(crs_a) != CRS.from_user_input(crs_b):
        raise ValueError(f"CRS mismatch: {crs_a} vs {crs_b}")
    if not all(
        math.isclose(a, b, rel_tol=0.0, abs_tol=transform_tolerance)
        for a, b in zip(transform_a, transform_b, strict=True)
    ):
        raise ValueError("Affine transforms do not match within tolerance")


def compute_water_change(
    mask_t1: np.ndarray,
    mask_t2: np.ndarray,
    *,
    transform: tuple[float, float, float, float, float, float] | None = None,
    crs: str | CRS | None = None,
    nodata_label: int = 255,
) -> WaterChangeResult:
    """Compare two aligned water masks (0=land, 1=water, 255=nodata)."""

    a = np.asarray(mask_t1)
    b = np.asarray(mask_t2)
    if a.ndim != 2 or b.shape != a.shape:
        raise ValueError("mask_t1 and mask_t2 must be 2D arrays with identical shapes")

    valid = (a != nodata_label) & (b != nodata_label)
    change = np.full(a.shape, CHANGE_NODATA, dtype=np.uint8)

    w1 = a == 1
    w2 = b == 1
    change[valid & ~w1 & ~w2] = CHANGE_PERSISTENT_NON_WATER
    change[valid & w1 & w2] = CHANGE_PERSISTENT_WATER
    change[valid & ~w1 & w2] = CHANGE_WATER_GAIN
    change[valid & w1 & ~w2] = CHANGE_WATER_LOSS

    pers_water = int(np.count_nonzero(change == CHANGE_PERSISTENT_WATER))
    pers_land = int(np.count_nonzero(change == CHANGE_PERSISTENT_NON_WATER))
    gain_px = int(np.count_nonzero(change == CHANGE_WATER_GAIN))
    loss_px = int(np.count_nonzero(change == CHANGE_WATER_LOSS))
    masked_px = int(np.count_nonzero(change == CHANGE_NODATA))
    overlap_fraction = (change.size - masked_px) / change.size if change.size > 0 else 0.0

    net_px = gain_px - loss_px
    gain_km2: float | None = None
    loss_km2: float | None = None
    net_km2: float | None = None

    if transform is not None and crs is not None:
        parsed_crs = CRS.from_user_input(crs)
        if not parsed_crs.is_projected:
            raise ValueError("CRS must be projected to compute area change in km^2")
        coeff_a, coeff_b, _, coeff_d, coeff_e, _ = transform
        pixel_area_m2 = abs(coeff_a * coeff_e - coeff_b * coeff_d)
        gain_km2 = (gain_px * pixel_area_m2) / 1_000_000.0
        loss_km2 = (loss_px * pixel_area_m2) / 1_000_000.0
        net_km2 = (net_px * pixel_area_m2) / 1_000_000.0

    agreement = evaluate_binary_mask(b, a, nodata_label=nodata_label)

    return WaterChangeResult(
        change_map=change,
        persistent_water_pixels=pers_water,
        persistent_non_water_pixels=pers_land,
        water_gain_pixels=gain_px,
        water_loss_pixels=loss_px,
        masked_pixels=masked_px,
        valid_overlap_fraction=overlap_fraction,
        net_change_pixels=net_px,
        net_change_km2=net_km2,
        water_gain_km2=gain_km2,
        water_loss_km2=loss_km2,
        agreement_metrics=agreement,
    )
