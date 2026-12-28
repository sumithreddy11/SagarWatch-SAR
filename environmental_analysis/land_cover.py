"""Rule-based coastal environmental land-cover classification."""

from dataclasses import dataclass

import numpy as np


CLASS_WATER = 1
CLASS_BARE_OR_URBAN = 2
CLASS_SPARSE_VEGETATION = 3
CLASS_DENSE_VEGETATION = 4
CLASS_NODATA = 255

LAND_COVER_LABELS = {
    CLASS_WATER: "surface_water",
    CLASS_BARE_OR_URBAN: "bare_or_built",
    CLASS_SPARSE_VEGETATION: "sparse_vegetation",
    CLASS_DENSE_VEGETATION: "dense_vegetation",
    CLASS_NODATA: "nodata",
}


@dataclass(frozen=True)
class LandCoverResult:
    """Classified coastal land-cover raster and class proportions."""

    classes: np.ndarray  # uint8
    class_counts: dict[str, int]
    class_fractions: dict[str, float]
    valid_pixels: int
    masked_pixels: int


def classify_coastal_land_cover(
    water_mask: np.ndarray,
    ndvi: np.ndarray,
    *,
    valid_mask: np.ndarray | None = None,
    sparse_threshold: float = 0.2,
    dense_threshold: float = 0.5,
) -> LandCoverResult:
    """Combine water mask and NDVI into four environmental land-cover classes."""

    water = np.asarray(water_mask)
    veg = np.asarray(ndvi, dtype=np.float64)
    if water.ndim != 2 or veg.shape != water.shape:
        raise ValueError("water_mask and ndvi must be 2D arrays with matching shapes")
    if dense_threshold <= sparse_threshold:
        raise ValueError("dense_threshold must be greater than sparse_threshold")

    valid = (water != CLASS_NODATA) & np.isfinite(veg)
    if valid_mask is not None:
        if valid_mask.shape != water.shape:
            raise ValueError("valid_mask shape must match raster shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    classes = np.full(water.shape, CLASS_NODATA, dtype=np.uint8)
    is_water = valid & (water == CLASS_WATER)
    non_water = valid & ~is_water

    classes[is_water] = CLASS_WATER
    classes[non_water & (veg < sparse_threshold)] = CLASS_BARE_OR_URBAN
    classes[non_water & (veg >= sparse_threshold) & (veg < dense_threshold)] = (
        CLASS_SPARSE_VEGETATION
    )
    classes[non_water & (veg >= dense_threshold)] = CLASS_DENSE_VEGETATION

    valid_px = int(np.count_nonzero(valid))
    masked_px = int(classes.size - valid_px)

    counts = {
        label: int(np.count_nonzero(classes == code))
        for code, label in LAND_COVER_LABELS.items()
        if code != CLASS_NODATA
    }
    fractions = {
        label: (count / valid_px if valid_px > 0 else 0.0)
        for label, count in counts.items()
    }

    return LandCoverResult(
        classes=classes,
        class_counts=counts,
        class_fractions=fractions,
        valid_pixels=valid_px,
        masked_pixels=masked_px,
    )
