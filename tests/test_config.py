

"""Tests for configuration loading and validation."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from shared.config import (
    SensorProfile,
    SensorRegistry,
    load_sensor_profiles,
)
from shared.schemas import SensorType


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = (
    PROJECT_ROOT / "configs" / "sensor_profiles.yaml"
)


@pytest.fixture
def registry_data():
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def test_load_sensor_profiles():
    registry = load_sensor_profiles(CONFIG_PATH)

    assert isinstance(registry, SensorRegistry)
    assert registry.schema_version == "1.0"


def test_registered_sensors():
    registry = load_sensor_profiles(CONFIG_PATH)

    assert set(registry.sensors) == {
        "sentinel_1",
        "eos_04",
        "nisar",
    }


def test_nested_sensor_profile():
    registry = load_sensor_profiles(CONFIG_PATH)
    profile = registry.sensors["sentinel_1"]

    assert isinstance(profile, SensorProfile)
    assert profile.name == SensorType.SENTINEL_1


def test_invalid_radar_band(registry_data):
    registry_data["sensors"]["sentinel_1"][
        "radar_band"
    ] = "ABC"

    with pytest.raises(ValidationError):
        SensorRegistry.model_validate(registry_data)


def test_invalid_polarization(registry_data):
    registry_data["sensors"]["sentinel_1"][
        "supported_polarizations"
    ] = ["INVALID"]

    with pytest.raises(ValidationError):
        SensorRegistry.model_validate(registry_data)


def test_invalid_schema_version(registry_data):
    registry_data["schema_version"] = "99.0"

    with pytest.raises(ValidationError):
        SensorRegistry.model_validate(registry_data)


def test_empty_sensor_registry(registry_data):
    registry_data["sensors"] = {}

    with pytest.raises(ValidationError):
        SensorRegistry.model_validate(registry_data)


def test_unknown_configuration_field(registry_data):
    registry_data["unknown_field"] = True

    with pytest.raises(ValidationError):
        SensorRegistry.model_validate(registry_data)


def test_missing_configuration_file(tmp_path):
    missing_file = tmp_path / "missing.yaml"

    with pytest.raises(FileNotFoundError):
        load_sensor_profiles(missing_file)


def test_malformed_yaml(tmp_path):
    invalid_file = tmp_path / "invalid.yaml"

    invalid_file.write_text(
        "sensors: [",
        encoding="utf-8",
    )

    with pytest.raises(yaml.YAMLError):
        load_sensor_profiles(invalid_file)
