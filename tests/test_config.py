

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


from shared.config import (
    TilingConfig,
    NormalizationConfig,
    load_processing_config,
)


def test_load_processing_config():
    path = PROJECT_ROOT / "configs" / "thresholds.yaml"

    config = load_processing_config(path)

    assert config.schema_version == "1.0"
    assert config.tiling.tile_size_px == 800
    assert config.tiling.overlap_px == 128
    assert config.normalization.db_min == -25.0
    assert config.normalization.db_max == 5.0


def test_tile_stride():
    config = TilingConfig(
        tile_size_px=800,
        overlap_px=128,
    )

    assert config.stride_px == 672


def test_zero_overlap():
    config = TilingConfig(
        tile_size_px=800,
        overlap_px=0,
    )

    assert config.stride_px == 800


@pytest.mark.parametrize("size", [0, -800])
def test_invalid_tile_size(size):
    with pytest.raises(ValidationError):
        TilingConfig(
            tile_size_px=size,
            overlap_px=0,
        )


@pytest.mark.parametrize("overlap", [-1, 800, 900])
def test_invalid_overlap(overlap):
    with pytest.raises(ValidationError):
        TilingConfig(
            tile_size_px=800,
            overlap_px=overlap,
        )


@pytest.mark.parametrize(
    "db_min, db_max",
    [(5.0, -25.0), (5.0, 5.0)],
)
def test_invalid_normalization_range(db_min, db_max):
    with pytest.raises(ValidationError):
        NormalizationConfig(
            db_min=db_min,
            db_max=db_max,
        )
