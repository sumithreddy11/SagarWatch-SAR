
"""Configuration loading and validation."""

from pathlib import Path
from typing import Literal
from pydantic import model_validator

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



class TilingConfig(BaseModel):
    """Configuration for raster window extraction."""

    model_config = ConfigDict(extra="forbid")

    tile_size_px: int = Field(gt=0, strict=True)
    overlap_px: int = Field(ge=0, strict=True)

    @model_validator(mode="after")
    def validate_overlap(self):
        if self.overlap_px >= self.tile_size_px:
            raise ValueError(
                "Overlap must be smaller than tile size"
            )

        return self

    @property
    def stride_px(self) -> int:
        return self.tile_size_px - self.overlap_px


class NormalizationConfig(BaseModel):
    """Configuration for decibel normalization."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    db_min: float
    db_max: float

    @model_validator(mode="after")
    def validate_db_range(self):
        if self.db_max <= self.db_min:
            raise ValueError(
                "db_max must be greater than db_min"
            )

        return self


class ProcessingConfig(BaseModel):
    """Validated raster processing configuration."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"]
    tiling: TilingConfig
    normalization: NormalizationConfig


def load_processing_config(
    path: str | Path,
) -> ProcessingConfig:
    """Load and validate processing configuration."""

    with Path(path).open("r", encoding="utf-8") as file:
        raw_config = yaml.safe_load(file)

    return ProcessingConfig.model_validate(raw_config)
