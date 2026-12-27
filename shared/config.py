
"""Configuration loading and validation."""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from shared.schemas import SensorType


class SensorProfile(BaseModel):
    """Validated sensor registry entry."""

    model_config = ConfigDict(extra="forbid")

    name: SensorType

    agency: str = Field(min_length=1)

    radar_band: Literal["L", "S", "C", "X"]

    product_types: list[str] = Field(
        default_factory=list
    )

    product_modes: list[str] = Field(
        default_factory=list
    )

    supported_polarizations: list[
        Literal["HH", "HV", "VH", "VV"]
    ] | None = None


class SensorRegistry(BaseModel):
    """Validated collection of sensor profiles."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"]

    sensors: dict[str, SensorProfile] = Field(
        min_length=1
    )


def load_sensor_profiles(
    path: str | Path,
) -> SensorRegistry:
    """Read and validate a YAML sensor registry."""

    config_path = Path(path)

    with config_path.open(
        "r", encoding="utf-8"
    ) as file:
        raw_config = yaml.safe_load(file)

    return SensorRegistry.model_validate(raw_config)
