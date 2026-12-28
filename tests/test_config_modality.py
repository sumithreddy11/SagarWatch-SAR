"""Tests for backward-compatible SAR and optical sensor configuration."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from shared.config import (
    SensorProfile,
    SensorRegistry,
    load_sensor_profiles,
)
from shared.schemas import DatasetSensorType, SensorModality, SensorType


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_existing_sensor_registry_loads_sar_and_optical():
    registry = load_sensor_profiles(
        PROJECT_ROOT / "configs" / "environmental_sensor_profiles.yaml"
    )
    assert "sentinel_1" in registry.sensors
    assert registry.sensors["sentinel_1"].modality == SensorModality.SAR
    assert registry.sensors["eos_04"].modality == SensorModality.SAR
    assert registry.sensors["nisar"].modality == SensorModality.SAR

    assert "sentinel_2" in registry.sensors
    assert registry.sensors["sentinel_2"].modality == SensorModality.OPTICAL
    assert registry.sensors["sentinel_2"].radar_band is None
    assert "B03" in registry.sensors["sentinel_2"].spectral_bands

    assert "landsat_8" in registry.sensors
    assert registry.sensors["landsat_8"].modality == SensorModality.OPTICAL
    assert registry.sensors["landsat_8"].radar_band is None

    assert "landsat_9" in registry.sensors
    assert registry.sensors["landsat_9"].modality == SensorModality.OPTICAL
    assert registry.sensors["landsat_9"].radar_band is None


def test_legacy_sar_profile_defaults_to_sar_modality():
    profile = SensorProfile(
        name=SensorType.SENTINEL_1,
        agency="ESA",
        radar_band="C",
        product_types=["GRD"],
        supported_polarizations=["VV", "VH"],
    )
    assert profile.modality == SensorModality.SAR
    assert profile.radar_band == "C"
    assert profile.spectral_bands == []


def test_optical_profile_valid_without_radar_fields():
    profile = SensorProfile(
        name=DatasetSensorType.SENTINEL_2,
        agency="ESA",
        modality=SensorModality.OPTICAL,
        product_types=["L2A"],
        spectral_bands=["B02", "B03", "B04", "B08", "B11"],
    )
    assert profile.modality == SensorModality.OPTICAL
    assert profile.radar_band is None
    assert profile.supported_polarizations is None


def test_sar_profile_requires_radar_band():
    with pytest.raises(ValidationError, match="radar_band"):
        SensorProfile(
            name=DatasetSensorType.SENTINEL_1,
            agency="ESA",
            modality=SensorModality.SAR,
            product_types=["GRD"],
        )


def test_sar_profile_rejects_optical_spectral_bands():
    with pytest.raises(ValidationError, match="spectral_bands"):
        SensorProfile(
            name=DatasetSensorType.SENTINEL_1,
            agency="ESA",
            modality=SensorModality.SAR,
            radar_band="C",
            spectral_bands=["B04"],
        )


def test_optical_profile_rejects_radar_band():
    with pytest.raises(ValidationError, match="radar_band"):
        SensorProfile(
            name=DatasetSensorType.SENTINEL_2,
            agency="ESA",
            modality=SensorModality.OPTICAL,
            radar_band="C",
        )


def test_optical_profile_rejects_polarizations():
    with pytest.raises(ValidationError, match="supported_polarizations"):
        SensorProfile(
            name=DatasetSensorType.LANDSAT_8,
            agency="USGS",
            modality=SensorModality.OPTICAL,
            supported_polarizations=["VV"],
        )


def test_mission_modality_mismatch_rejected_for_sar_as_optical():
    with pytest.raises(ValidationError, match="modality"):
        SensorProfile(
            name=DatasetSensorType.SENTINEL_1,
            agency="ESA",
            modality=SensorModality.OPTICAL,
        )


def test_mission_modality_mismatch_rejected_for_optical_as_sar():
    with pytest.raises(ValidationError, match="modality"):
        SensorProfile(
            name=DatasetSensorType.SENTINEL_2,
            agency="ESA",
            modality=SensorModality.SAR,
            radar_band="C",
        )


def test_unknown_sensor_allows_unknown_modality():
    profile = SensorProfile(
        name=DatasetSensorType.UNKNOWN,
        agency="Test Agency",
        modality=SensorModality.UNKNOWN,
    )
    assert profile.modality == SensorModality.UNKNOWN


def test_registry_accepts_legacy_yaml_dict_without_modality():
    registry = SensorRegistry.model_validate(
        {
            "schema_version": "1.0",
            "sensors": {
                "sentinel_1": {
                    "name": "Sentinel-1",
                    "agency": "ESA",
                    "radar_band": "C",
                    "product_types": ["GRD"],
                    "supported_polarizations": ["VV", "VH"],
                }
            },
        }
    )
    assert registry.sensors["sentinel_1"].modality == SensorModality.SAR
