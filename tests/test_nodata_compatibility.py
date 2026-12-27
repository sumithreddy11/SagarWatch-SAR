
"""Boundary tests for raster datatype and NoData compatibility."""

import pytest
from pydantic import ValidationError

from shared.schemas import RasterBandMeta


# ============================================================
# Valid integer NoData values
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("uint8", 0),
        ("uint8", 255),
        ("uint16", 0),
        ("uint16", 65535),
        ("int16", -32768),
        ("int16", 32767),
        ("int32", -2147483648),
        ("int32", 2147483647),
        ("uint8", 255.0),
        ("int16", -9999.0),
    ],
)
def test_valid_integer_nodata(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == nodata


# ============================================================
# Invalid integer NoData values
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("uint8", -1),
        ("uint8", 256),
        ("uint16", -1),
        ("uint16", 65536),
        ("int16", -32769),
        ("int16", 32768),
        ("int32", -2147483649),
        ("int32", 2147483648),
    ],
)
def test_integer_nodata_outside_range(dtype, nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype=dtype,
            nodata=nodata,
        )


# ============================================================
# Fractional values with integer datatypes
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("uint8", 0.5),
        ("uint8", 254.5),
        ("uint16", 100.25),
        ("int16", -9999.5),
        ("int32", 1000.75),
    ],
)
def test_fractional_integer_nodata(dtype, nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype=dtype,
            nodata=nodata,
        )


# ============================================================
# NaN compatibility
# ============================================================

@pytest.mark.parametrize(
    "dtype",
    ["uint8", "uint16", "int16", "int32"],
)
@pytest.mark.parametrize(
    "nodata",
    ["NaN", float("nan")],
)
def test_integer_dtype_rejects_nan(dtype, nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype=dtype,
            nodata=nodata,
        )


@pytest.mark.parametrize(
    "dtype",
    ["float32", "float64"],
)
@pytest.mark.parametrize(
    "nodata",
    ["NaN", float("nan")],
)
def test_float_dtype_accepts_nan(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == "NaN"


# ============================================================
# Floating-point compatibility
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("float32", 0.0),
        ("float32", -9999.5),
        ("float32", 1e30),
        ("float64", 1e100),
        ("float64", -1e100),
    ],
)
def test_valid_floating_nodata(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == nodata


@pytest.mark.parametrize(
    "nodata",
    [1e40, -1e40],
)
def test_float32_nodata_outside_range(nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype="float32",
            nodata=nodata,
        )


# ============================================================
# Missing NoData declaration
# ============================================================

@pytest.mark.parametrize(
    "dtype",
    [
        "uint8",
        "uint16",
        "int16",
        "int32",
        "float32",
        "float64",
    ],
)
def test_dtype_accepts_undefined_nodata(dtype):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=None,
    )

    assert band.nodata is None
