"""Optical vegetation indicator calculations with explicit masking."""

from dataclasses import dataclass

import numpy as np

from environmental_analysis.water import compute_normalized_difference


@dataclass(frozen=True)
class VegetationIndexResult:
    """Computed vegetation index array and summary statistics."""

    name: str
    index: np.ndarray  # float64, NaN where masked
    valid_mask: np.ndarray  # bool
    valid_pixels: int
    masked_pixels: int
    min_value: float | None
    max_value: float | None
    mean_value: float | None
    median_value: float | None
    std_value: float | None
    dense_vegetation_fraction: float | None  # index >= 0.5
    sparse_vegetation_fraction: float | None  # 0.2 <= index < 0.5


def _summarize_index(
    name: str,
    index: np.ndarray,
    valid: np.ndarray,
) -> VegetationIndexResult:
    valid_vals = index[valid]
    valid_px = int(valid_vals.size)
    masked_px = int(index.size - valid_px)

    if valid_px == 0:
        return VegetationIndexResult(
            name=name,
            index=index,
            valid_mask=valid,
            valid_pixels=0,
            masked_pixels=masked_px,
            min_value=None,
            max_value=None,
            mean_value=None,
            median_value=None,
            std_value=None,
            dense_vegetation_fraction=None,
            sparse_vegetation_fraction=None,
        )

    dense_px = int(np.count_nonzero(valid_vals >= 0.5))
    sparse_px = int(np.count_nonzero((valid_vals >= 0.2) & (valid_vals < 0.5)))

    return VegetationIndexResult(
        name=name,
        index=index,
        valid_mask=valid,
        valid_pixels=valid_px,
        masked_pixels=masked_px,
        min_value=float(np.min(valid_vals)),
        max_value=float(np.max(valid_vals)),
        mean_value=float(np.mean(valid_vals)),
        median_value=float(np.median(valid_vals)),
        std_value=float(np.std(valid_vals)),
        dense_vegetation_fraction=dense_px / valid_px,
        sparse_vegetation_fraction=sparse_px / valid_px,
    )


def compute_ndvi(
    nir: np.ndarray,
    red: np.ndarray,
    *,
    valid_mask: np.ndarray | None = None,
) -> VegetationIndexResult:
    """Compute NDVI = (NIR - Red) / (NIR + Red) with safe masking."""

    index, valid = compute_normalized_difference(
        nir, red, valid_mask=valid_mask
    )
    return _summarize_index("NDVI", index, valid)
