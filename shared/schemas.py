
"""Shared data contracts for SagarWatch-SAR."""

from datetime import datetime
from enum import Enum
from pydantic import model_validator

from pydantic import BaseModel, ConfigDict, Field, AwareDatetime


class SensorType(str, Enum):
    SENTINEL_1 = "Sentinel-1"
    EOS_04 = "EOS-04"
    NISAR = "NISAR"


class SarSceneMeta(BaseModel):
    """Validated metadata for a SAR satellite scene."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    scene_id: str = Field(min_length=1)
    sensor: SensorType
    acquisition_time: AwareDatetime

    source_path: str = Field(min_length=1)
    crs: str = Field(min_length=1)

    width_px: int = Field(gt=0)
    height_px: int = Field(gt=0)

    pixel_spacing_x_m: float = Field(gt=0)
    pixel_spacing_y_m: float = Field(gt=0)


class BoundingBox(BaseModel):
    """Axis-aligned bounding box in image pixel coordinates."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    x_min: float = Field(ge=0)
    y_min: float = Field(ge=0)
    x_max: float = Field(gt=0)
    y_max: float = Field(gt=0)

    @model_validator(mode="after")
    def validate_bounds(self):
        if self.x_max <= self.x_min:
            raise ValueError("x_max must be greater than x_min")

        if self.y_max <= self.y_min:
            raise ValueError("y_max must be greater than y_min")

        return self

    @property
    def width(self) -> float:
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        return self.y_max - self.y_min

    @property
    def area(self) -> float:
        return self.width * self.height


class RawDetection(BaseModel):
    """Generic detection record for offline image evaluation."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    detection_id: str = Field(min_length=1)
    scene_id: str = Field(min_length=1)
    method: str = Field(min_length=1)

    bbox: BoundingBox

    confidence: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
    )

class ReviewStatus(str, Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    INCONCLUSIVE = "inconclusive"


class EvidenceTrace(BaseModel):
    """Auditable evidence record for offline research."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    trace_id: str = Field(min_length=1)
    detection_id: str = Field(min_length=1)

    created_at: AwareDatetime

    observations: list[str] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )

    review_status: ReviewStatus = ReviewStatus.PENDING
