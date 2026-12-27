
"""Configuration loading and validation."""

from pathlib import Path
from typing import Literal
from pydantic import model_validator

import yaml
from pydantic import BaseModel, ConfigDict, Field

from shared.schemas import (
    DATASET_SENSOR_MODALITIES,
    DatasetSensorType,
    SensorModality,
    SensorType,
)


class SensorProfile(BaseModel):
    """Validated sensor registry entry supporting SAR and optical missions."""

    model_config = ConfigDict(extra="forbid")

    name: SensorType | DatasetSensorType

    agency: str = Field(min_length=1)

    modality: SensorModality = SensorModality.SAR

    radar_band: Literal["L", "S", "C", "X"] | None = None

    product_types: list[str] = Field(
        default_factory=list
    )

    product_modes: list[str] = Field(
        default_factory=list
    )

    supported_polarizations: list[
        Literal["HH", "HV", "VH", "VV"]
    ] | None = None

    spectral_bands: list[str] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_modality_compatibility(self):
        """Ensure mission identity, modality, and sensor attributes agree."""

        if isinstance(self.name, DatasetSensorType):
            expected_modality = DATASET_SENSOR_MODALITIES.get(self.name)
            if (
                expected_modality is not None
                and self.modality != expected_modality
            ):
                raise ValueError(
                    f"Sensor {self.name.value} requires modality "
                    f"{expected_modality.value}, got {self.modality.value}"
                )

        if self.modality == SensorModality.SAR:
            if self.radar_band is None:
                raise ValueError(
                    "SAR sensor profiles must define radar_band"
                )
            if self.spectral_bands:
                raise ValueError(
                    "SAR sensor profiles must not define spectral_bands"
                )

        elif self.modality == SensorModality.OPTICAL:
            if self.radar_band is not None:
                raise ValueError(
                    "Optical sensor profiles must not define radar_band"
                )
            if self.supported_polarizations is not None:
                raise ValueError(
                    "Optical sensor profiles must not define "
                    "supported_polarizations"
                )

        return self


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
