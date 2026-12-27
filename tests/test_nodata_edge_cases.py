
"""Advanced boundary tests for raster NoData metadata."""

import json

import numpy as np
import pytest

from pydantic import ValidationError

from shared.schemas import RasterBandMeta


# ============================================================
# Signed and unsigned 64-bit integer boundaries
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("int64", -(2**63)),
        ("int64", 2**63 - 1),
        ("uint64", 0),
        ("uint64", 2**64 - 1),
        ("int64", 2**53 + 1),
        ("uint64", 2**53 + 1),
    ],
)
def test_valid_64bit_integer_nodata(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == nodata
    assert isinstance(band.nodata, int)


@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("int64", -(2**63) - 1),
        ("int64", 2**63),
        ("uint64", -1),
        ("uint64", 2**64),
    ],
)
def test_invalid_64bit_integer_nodata(dtype, nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype=dtype,
            nodata=nodata,
        )


# ============================================================
# NumPy scalar normalization
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata,expected",
    [
        ("uint8", np.uint8(255), 255),
        ("int16", np.int16(-9999), -9999),
        ("int32", np.int32(100), 100),
        ("int64", np.int64(2**63 - 1), 2**63 - 1),
        ("uint64", np.uint64(2**64 - 1), 2**64 - 1),
    ],
)
def test_numpy_integer_scalar(dtype, nodata, expected):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == expected
    assert isinstance(band.nodata, int)


@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("float32", np.float32(-9999.5)),
        ("float32", np.float32(0.125)),
        ("float64", np.float64(-9999.25)),
    ],
)
def test_numpy_floating_scalar(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    assert band.nodata == float(nodata)
    assert isinstance(band.nodata, float)


@pytest.mark.parametrize(
    "nodata",
    [
        np.float32(np.nan),
        np.float64(np.nan),
    ],
)
def test_numpy_nan_normalization(nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype="float32",
        nodata=nodata,
    )

    assert band.nodata == "NaN"


@pytest.mark.parametrize(
    "nodata",
    [
        np.float32(np.inf),
        np.float32(-np.inf),
        np.float64(np.inf),
        np.float64(-np.inf),
    ],
)
def test_numpy_infinity_rejected(nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype="float32",
            nodata=nodata,
        )


@pytest.mark.parametrize(
    "nodata",
    [
        np.bool_(True),
        np.bool_(False),
    ],
)
def test_numpy_boolean_rejected(nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype="uint8",
            nodata=nodata,
        )


# ============================================================
# Floating-point underflow
# ============================================================

@pytest.mark.parametrize(
    "nodata",
    [
        1e-50,
        -1e-50,
        1e-100,
        -1e-100,
    ],
)
def test_float32_underflow_rejected(nodata):
    with pytest.raises(ValidationError):
        RasterBandMeta(
            band_index=1,
            dtype="float32",
            nodata=nodata,
        )


@pytest.mark.parametrize(
    "nodata",
    [
        float(np.finfo(np.float32).tiny),
        float(np.finfo(np.float32).smallest_subnormal),
        -float(np.finfo(np.float32).smallest_subnormal),
        0.0,
        -0.0,
    ],
)
def test_valid_small_float32_nodata(nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype="float32",
        nodata=nodata,
    )

    assert band.nodata == nodata


def test_ordinary_float32_rounding_allowed():
    band = RasterBandMeta(
        band_index=1,
        dtype="float32",
        nodata=0.1,
    )

    assert band.nodata == 0.1


# ============================================================
# Complex datatype policy
# ============================================================

@pytest.mark.parametrize(
    "dtype",
    [
        "complex64",
        "complex128",
    ],
)
def test_complex_dtype_without_nodata(dtype):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=None,
    )

    assert band.dtype == dtype
    assert band.nodata is None


@pytest.mark.parametrize(
    "dtype",
    [
        "complex64",
        "complex128",
    ],
)
@pytest.mark.parametrize(
    "nodata",
    [
        0,
        -9999,
        "NaN",
    ],
)
def test_complex_dtype_explicit_nodata_rejected(
    dtype,
    nodata,
):
    with pytest.raises(
        ValidationError,
        match="Explicit NoData validation is unsupported",
    ):
        RasterBandMeta(
            band_index=1,
            dtype=dtype,
            nodata=nodata,
        )


# ============================================================
# Exact integer JSON serialization
# ============================================================

@pytest.mark.parametrize(
    "dtype,nodata",
    [
        ("int64", -(2**63)),
        ("int64", 2**63 - 1),
        ("uint64", 2**64 - 1),
        ("int64", 2**53 + 1),
        ("uint64", 2**53 + 1),
    ],
)
def test_large_integer_json_roundtrip(dtype, nodata):
    band = RasterBandMeta(
        band_index=1,
        dtype=dtype,
        nodata=nodata,
    )

    payload = band.model_dump_json()

    decoded = json.loads(payload)

    assert decoded["nodata"] == nodata
    assert isinstance(decoded["nodata"], int)

    restored = RasterBandMeta.model_validate_json(
        payload
    )

    assert restored == band
    assert restored.nodata == nodata
    assert isinstance(restored.nodata, int)
