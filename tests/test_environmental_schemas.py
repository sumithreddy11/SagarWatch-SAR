
"""Unit tests for civilian environmental dataset contracts."""

import json

import pytest
from pydantic import ValidationError

from shared.schemas import (
    DatasetProvenance,
    DatasetSensorType,
    RasterBandMeta,
    RasterDatasetMeta,
    SarSceneMeta,
    SensorModality,
    SensorType,
)


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def provenance_data():
    return {
        "provider": "Synthetic test provider",
        "source_url": "https://example.org/test-raster.tif",
        "downloaded_at": "2026-01-01T10:00:00Z",
        "sha256": "a" * 64,
        "license": None,
        "product_id": "TEST_PRODUCT_001",
        "processing_level": None,
        "limitations": [
            "Synthetic metadata for unit testing"
        ],
    }


@pytest.fixture
def band_data():
    return {
        "band_index": 1,
        "name": "test_band",
        "dtype": "float32",
        "nodata": -9999.0,
        "units": None,
        "description": "Synthetic test band",
    }


@pytest.fixture
def dataset_data(provenance_data, band_data):
    return {
        "dataset_id": "TEST_DATASET_001",
        "sensor": "Sentinel-2",
        "modality": "optical",
        "observation_time": "2026-01-01T06:00:00Z",
        "source_path": "data/raw/test-raster.tif",
        "crs": "EPSG:32643",
        "transform": (
            10.0, 0.0, 500000.0,
            0.0, -10.0, 1500000.0,
        ),
        "width_px": 100,
        "height_px": 100,
        "band_count": 1,
        "bands": [band_data],
        "provenance": provenance_data,
    }


# ============================================================
# Sensor enumeration isolation
# ============================================================

def test_legacy_sensor_values_preserved():
    assert {sensor.value for sensor in SensorType} == {
        "Sentinel-1",
        "EOS-04",
        "NISAR",
    }


def test_environmental_sensor_values():
    assert {sensor.value for sensor in DatasetSensorType} == {
        "Sentinel-1",
        "Sentinel-2",
        "Landsat-8",
        "Landsat-9",
        "EOS-04",
        "NISAR",
        "Unknown",
    }


@pytest.mark.parametrize(
    "sensor",
    ["Sentinel-2", "Landsat-8", "Landsat-9", "Unknown"],
)
def test_legacy_scene_rejects_new_sensor_values(sensor):
    with pytest.raises(ValidationError):
        SarSceneMeta(
            scene_id="LEGACY_TEST",
            sensor=sensor,
            acquisition_time="2026-01-01T06:00:00Z",
            source_path="data/raw/test.tif",
            crs="EPSG:32643",
            width_px=100,
            height_px=100,
            pixel_spacing_x_m=10.0,
            pixel_spacing_y_m=10.0,
        )


# ============================================================
# Dataset provenance
# ============================================================

def test_valid_provenance(provenance_data):
    provenance = DatasetProvenance(**provenance_data)

    assert provenance.provider == "Synthetic test provider"
    assert provenance.sha256 == "a" * 64
    assert provenance.downloaded_at.tzinfo is not None


def test_checksum_normalization(provenance_data):
    provenance_data["sha256"] = "A" * 64

    provenance = DatasetProvenance(**provenance_data)

    assert provenance.sha256 == "a" * 64


@pytest.mark.parametrize(
    "checksum",
    [
        "",
        "a" * 63,
        "a" * 65,
        "g" * 64,
        " " * 64,
    ],
)
def test_invalid_checksum(provenance_data, checksum):
    provenance_data["sha256"] = checksum

    with pytest.raises(ValidationError):
        DatasetProvenance(**provenance_data)


@pytest.mark.parametrize(
    "url",
    [
        "not-a-url",
        "ftp://example.org/file.tif",
        "",
    ],
)
def test_invalid_source_url(provenance_data, url):
    provenance_data["source_url"] = url

    with pytest.raises(ValidationError):
        DatasetProvenance(**provenance_data)


def test_download_timestamp_requires_timezone(provenance_data):
    provenance_data["downloaded_at"] = "2026-01-01T10:00:00"

    with pytest.raises(ValidationError):
        DatasetProvenance(**provenance_data)


@pytest.mark.parametrize("provider", ["", "   "])
def test_invalid_provider(provenance_data, provider):
    provenance_data["provider"] = provider

    with pytest.raises(ValidationError):
        DatasetProvenance(**provenance_data)


def test_unknown_license_preserved(provenance_data):
    provenance_data["license"] = None

    provenance = DatasetProvenance(**provenance_data)

    assert provenance.license is None


def test_independent_provenance_limitations(provenance_data):
    del provenance_data["limitations"]

    first = DatasetProvenance(**provenance_data)
    second = DatasetProvenance(**provenance_data)

    first.limitations.append("Test limitation")

    assert first.limitations == ["Test limitation"]
    assert second.limitations == []


def test_provenance_rejects_extra_fields(provenance_data):
    provenance_data["unexpected"] = True

    with pytest.raises(ValidationError):
        DatasetProvenance(**provenance_data)


def test_provenance_serialization(provenance_data):
    provenance = DatasetProvenance(**provenance_data)

    restored = DatasetProvenance.model_validate_json(
        provenance.model_dump_json()
    )

    assert restored == provenance


# ============================================================
# Raster band metadata
# ============================================================

def test_valid_band(band_data):
    band = RasterBandMeta(**band_data)

    assert band.band_index == 1
    assert band.dtype == "float32"
    assert band.nodata == -9999.0


@pytest.mark.parametrize(
    "index",
    [0, -1, 1.5, "1", True],
)
def test_invalid_band_index(band_data, index):
    band_data["band_index"] = index

    with pytest.raises(ValidationError):
        RasterBandMeta(**band_data)


@pytest.mark.parametrize(
    "dtype",
    ["uint8", "uint16", "int16", "float32", "float64"],
)
def test_supported_band_dtype(band_data, dtype):
    band_data["dtype"] = dtype
    band_data["nodata"] = None

    band = RasterBandMeta(**band_data)

    assert band.dtype == dtype


def test_invalid_band_dtype(band_data):
    band_data["dtype"] = "invalid_dtype"

    with pytest.raises(ValidationError):
        RasterBandMeta(**band_data)


@pytest.mark.parametrize(
    "nodata",
    [None, 0, -9999, -9999.5],
)
def test_valid_numeric_nodata(band_data, nodata):
    band_data["nodata"] = nodata

    band = RasterBandMeta(**band_data)

    assert band.nodata == nodata


def test_nan_nodata_normalization(band_data):
    band_data["nodata"] = float("nan")

    band = RasterBandMeta(**band_data)

    assert band.nodata == "NaN"


def test_nan_nodata_json_serialization(band_data):
    band_data["nodata"] = float("nan")

    band = RasterBandMeta(**band_data)

    payload = band.model_dump_json()

    assert json.loads(payload)["nodata"] == "NaN"

    restored = RasterBandMeta.model_validate_json(payload)

    assert restored == band


@pytest.mark.parametrize(
    "nodata",
    [
        float("inf"),
        float("-inf"),
        True,
        False,
        "invalid",
        "9999",
    ],
)
def test_invalid_nodata(band_data, nodata):
    band_data["nodata"] = nodata

    with pytest.raises(ValidationError):
        RasterBandMeta(**band_data)


def test_band_rejects_extra_fields(band_data):
    band_data["unexpected"] = True

    with pytest.raises(ValidationError):
        RasterBandMeta(**band_data)


# ============================================================
# Environmental raster metadata
# ============================================================

def test_valid_environmental_dataset(dataset_data):
    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.dataset_id == "TEST_DATASET_001"
    assert dataset.sensor == DatasetSensorType.SENTINEL_2
    assert dataset.modality == SensorModality.OPTICAL
    assert dataset.width_px == 100
    assert dataset.height_px == 100
    assert dataset.band_count == 1

    assert isinstance(
        dataset.provenance,
        DatasetProvenance,
    )

    assert isinstance(
        dataset.bands[0],
        RasterBandMeta,
    )


def test_unknown_observation_time(dataset_data):
    dataset_data["observation_time"] = None

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.observation_time is None


def test_observation_time_requires_timezone(dataset_data):
    dataset_data["observation_time"] = "2026-01-01T06:00:00"

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_unknown_sensor_identity(dataset_data):
    dataset_data["sensor"] = "Unknown"
    dataset_data["modality"] = "unknown"

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.sensor == DatasetSensorType.UNKNOWN
    assert dataset.modality == SensorModality.UNKNOWN


def test_unknown_sensor_with_known_modality(dataset_data):
    dataset_data["sensor"] = "Unknown"
    dataset_data["modality"] = "optical"

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.sensor == DatasetSensorType.UNKNOWN
    assert dataset.modality == SensorModality.OPTICAL


def test_invalid_sensor_identity(dataset_data):
    dataset_data["sensor"] = "InvalidSensor"

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


@pytest.mark.parametrize(
    "sensor,modality",
    [
        ("Sentinel-1", "sar"),
        ("Sentinel-2", "optical"),
        ("Landsat-8", "optical"),
        ("Landsat-9", "optical"),
        ("EOS-04", "sar"),
        ("NISAR", "sar"),
    ],
)
def test_valid_sensor_modality(
    dataset_data,
    sensor,
    modality,
):
    dataset_data["sensor"] = sensor
    dataset_data["modality"] = modality

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.sensor.value == sensor
    assert dataset.modality.value == modality


@pytest.mark.parametrize(
    "sensor,modality",
    [
        ("Sentinel-1", "optical"),
        ("Sentinel-2", "sar"),
        ("Landsat-8", "sar"),
        ("Landsat-9", "unknown"),
        ("EOS-04", "optical"),
        ("NISAR", "unknown"),
    ],
)
def test_invalid_sensor_modality(
    dataset_data,
    sensor,
    modality,
):
    dataset_data["sensor"] = sensor
    dataset_data["modality"] = modality

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


@pytest.mark.parametrize(
    "field",
    ["width_px", "height_px", "band_count"],
)
@pytest.mark.parametrize(
    "value",
    [0, -1, 1.5, "100", True],
)
def test_invalid_raster_dimensions(
    dataset_data,
    field,
    value,
):
    dataset_data[field] = value

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


@pytest.mark.parametrize(
    "crs",
    ["EPSG:32643", "EPSG:4326"],
)
def test_valid_crs(dataset_data, crs):
    dataset_data["crs"] = crs

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.crs == crs


@pytest.mark.parametrize(
    "crs",
    ["", "   ", "INVALID_CRS"],
)
def test_invalid_crs(dataset_data, crs):
    dataset_data["crs"] = crs

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_valid_rotated_affine(dataset_data):
    dataset_data["transform"] = (
        10.0, 2.0, 500000.0,
        1.0, -10.0, 1500000.0,
    )

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.transform == dataset_data["transform"]


@pytest.mark.parametrize(
    "transform",
    [
        (10.0, 0.0, 0.0, 0.0, 0.0, 0.0),
        (1.0, 2.0, 0.0, 2.0, 4.0, 0.0),
        (float("nan"), 0.0, 0.0, 0.0, -10.0, 0.0),
        (10.0, 0.0, float("inf"), 0.0, -10.0, 0.0),
        (10.0, 0.0, 0.0),
        (1e308, 0.0, 0.0, 0.0, 1e308, 0.0),
    ],
)
def test_invalid_affine(dataset_data, transform):
    dataset_data["transform"] = transform

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_band_count_mismatch(dataset_data):
    dataset_data["band_count"] = 2

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_empty_band_metadata(dataset_data):
    dataset_data["bands"] = []

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_duplicate_band_indices(dataset_data, band_data):
    dataset_data["band_count"] = 2
    dataset_data["bands"] = [
        band_data.copy(),
        band_data.copy(),
    ]

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_noncontiguous_band_indices(dataset_data, band_data):
    dataset_data["band_count"] = 2

    second_band = band_data.copy()
    second_band["band_index"] = 3

    dataset_data["bands"] = [
        band_data.copy(),
        second_band,
    ]

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_valid_multiband_dataset(dataset_data, band_data):
    second_band = band_data.copy()
    second_band["band_index"] = 2
    second_band["name"] = "second_band"

    dataset_data["band_count"] = 2

    dataset_data["bands"] = [
        band_data.copy(),
        second_band,
    ]

    dataset = RasterDatasetMeta(**dataset_data)

    assert dataset.band_count == 2

    assert [
        band.band_index for band in dataset.bands
    ] == [1, 2]


def test_dataset_rejects_extra_fields(dataset_data):
    dataset_data["unexpected"] = True

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_invalid_nested_provenance(dataset_data):
    dataset_data["provenance"]["sha256"] = "invalid"

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_invalid_nested_band(dataset_data):
    dataset_data["bands"][0]["band_index"] = 0

    with pytest.raises(ValidationError):
        RasterDatasetMeta(**dataset_data)


def test_dataset_json_roundtrip(dataset_data):
    dataset = RasterDatasetMeta(**dataset_data)

    payload = dataset.model_dump_json()

    restored = RasterDatasetMeta.model_validate_json(
        payload
    )

    assert restored == dataset


def test_dataset_nan_nodata_roundtrip(dataset_data):
    dataset_data["bands"][0]["nodata"] = float("nan")

    dataset = RasterDatasetMeta(**dataset_data)

    payload = dataset.model_dump_json()

    decoded = json.loads(payload)

    assert decoded["bands"][0]["nodata"] == "NaN"

    restored = RasterDatasetMeta.model_validate_json(
        payload
    )

    assert restored == dataset
