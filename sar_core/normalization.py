"""Numerical raster normalization for offline research."""

from typing import Literal

import numpy as np

from shared.config import NormalizationConfig


InputUnits = Literal["linear_intensity", "db"]

_EPSILON = 1e-12


def normalize_raster(
    data: np.ndarray | np.ma.MaskedArray,
    config: NormalizationConfig,
    *,
    input_units: InputUnits,
) -> np.ma.MaskedArray:
    """Clip confirmed intensity or dB data to the configured uint8 range.

    This operation does not perform sensor-specific radiometric calibration.
    Existing masks, non-finite pixels and invalid negative linear intensities
    are excluded. Zero linear intensity is floored using a positive epsilon.
    """

    if input_units not in ("linear_intensity", "db"):
        raise ValueError("Unsupported input units")

    source = np.ma.asarray(data)

    if source.dtype.kind not in "iuf":
        raise ValueError(
            "Raster data must contain real numeric values"
        )

    values = np.asarray(
        source.data,
        dtype=np.float64,
    )

    mask = (
        np.ma.getmaskarray(source)
        | ~np.isfinite(values)
    )

    if input_units == "linear_intensity":
        mask |= values < 0

    valid = ~mask

    db_values = values[valid]

    if input_units == "linear_intensity":
        db_values = 10.0 * np.log10(
            np.maximum(db_values, _EPSILON)
        )

    clipped = np.clip(
        db_values,
        config.db_min,
        config.db_max,
    )

    scaled = (
        (clipped - config.db_min)
        / (config.db_max - config.db_min)
    ) * 255.0

    normalized = np.zeros(
        values.shape,
        dtype=np.uint8,
    )

    normalized[valid] = np.rint(
        scaled
    ).astype(np.uint8)

    return np.ma.array(
        normalized,
        mask=mask,
        fill_value=0,
    )