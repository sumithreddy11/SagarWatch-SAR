
"""Shared data contracts for SagarWatch-SAR."""

import math
from enum import Enum
from typing import Annotated, Literal

import numpy as np

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
    field_validator,
    model_validator,
)

from rasterio.crs import CRS
from rasterio.dtypes import check_dtype


# ============================================================
# Common validation types
# ============================================================

NonEmptyString = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
    ),
]

PositiveInteger = Annotated[
    int,
    Field(gt=0, strict=True),
]

SHA256Digest = Annotated[
    str,
    StringConstraints(
        pattern=r"^[0-9a-fA-F]{64}$",
    ),
]


# ============================================================
# Legacy sensor identity
# ============================================================

class SensorType(str, Enum):
    """Original sensor identities retained for compatibility."""

    SENTINEL_1 = "Sentinel-1"
    EOS_04 = "EOS-04"
    NISAR = "NISAR"


# ============================================================
# Environmental dataset sensor identity
# ============================================================

class DatasetSensorType(str, Enum):
    """Sensor identities for environmental raster datasets."""

    SENTINEL_1 = "Sentinel-1"
    SENTINEL_2 = "Sentinel-2"
    LANDSAT_8 = "Landsat-8"
    LANDSAT_9 = "Landsat-9"
    EOS_04 = "EOS-04"
    NISAR = "NISAR"
    UNKNOWN = "Unknown"


class SensorModality(str, Enum):
    """Satellite observation technology."""

    SAR = "sar"
    OPTICAL = "optical"
    UNKNOWN = "unknown"


DATASET_SENSOR_MODALITIES = {
    DatasetSensorType.SENTINEL_1: SensorModality.SAR,
    DatasetSensorType.SENTINEL_2: SensorModality.OPTICAL,
    DatasetSensorType.LANDSAT_8: SensorModality.OPTICAL,
    DatasetSensorType.LANDSAT_9: SensorModality.OPTICAL,
    DatasetSensorType.EOS_04: SensorModality.SAR,
    DatasetSensorType.NISAR: SensorModality.SAR,
}


# ============================================================
# Civilian environmental dataset contracts
# ============================================================

class DatasetProvenance(BaseModel):
    """Source, integrity and licensing metadata."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    provider: NonEmptyString
    source_url: HttpUrl
    downloaded_at: AwareDatetime
    sha256: SHA256Digest

    license: NonEmptyString | None = None
    product_id: NonEmptyString | None = None
    processing_level: NonEmptyString | None = None

    limitations: list[NonEmptyString] = Field(
        default_factory=list
    )

    @field_validator("sha256")
    @classmethod
    def normalize_checksum(cls, value: str) -> str:
        """Store SHA-256 digests consistently."""

        return value.lower()


class RasterBandMeta(BaseModel):
    """Metadata describing an individual raster band."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    band_index: PositiveInteger

    name: NonEmptyString | None = None
    dtype: NonEmptyString

    nodata: int | float | Literal["NaN"] | None = None

    units: NonEmptyString | None = None
    description: NonEmptyString | None = None

    @field_validator("dtype")
    @classmethod
    def validate_dtype(cls, value: str) -> str:
        """Reject unsupported raster data types."""

        if not check_dtype(value):
            raise ValueError(
                f"Unsupported raster data type: {value}"
            )

        return value

    @field_validator("nodata", mode="before")
    @classmethod
    def normalize_nodata(cls, value):
        """Represent NaN NoData using a JSON-safe token."""

        if value is None:
            return None

        if isinstance(value, (bool, np.bool_)):
            raise ValueError(
                "Boolean values are not valid NoData values"
            )

        if isinstance(value, str):
            if value == "NaN":
                return value

            raise ValueError(
                "NoData strings must use the token 'NaN'"
            )

        if isinstance(value, np.integer):
            value = int(value)

        if isinstance(value, np.floating):
            value = float(value)

        if isinstance(value, float):
            if math.isnan(value):
                return "NaN"

            if math.isinf(value):
                raise ValueError(
                    "Infinite NoData values are unsupported"
                )

        if not isinstance(value, (int, float)):
            raise ValueError(
                "NoData must be numeric, NaN or None"
            )

        return value

    @model_validator(mode="after")
    def validate_nodata_compatibility(self):
        """Validate NoData against the declared raster datatype."""

        value = self.nodata

        # No declared NoData value requires no range check.
        if value is None:
            return self

        # Rasterio supports some datatype names that do not
        # have a direct NumPy dtype equivalent.
        try:
            dtype = np.dtype(self.dtype)

        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"NoData validation is unsupported for "
                f"datatype {self.dtype}"
            ) from exc

        # ----------------------------------------------------
        # Integer raster datatypes
        # ----------------------------------------------------

        if np.issubdtype(dtype, np.integer):

            if value == "NaN":
                raise ValueError(
                    f"NaN NoData is incompatible with "
                    f"integer datatype {self.dtype}"
                )

            if isinstance(value, float):
                if not value.is_integer():
                    raise ValueError(
                        f"NoData must be integral for "
                        f"datatype {self.dtype}"
                    )

            # Convert integral values to Python integers
            # before comparing against datatype boundaries.
            integer_value = int(value)

            limits = np.iinfo(dtype)

            minimum = int(limits.min)
            maximum = int(limits.max)

            if not minimum <= integer_value <= maximum:
                raise ValueError(
                    f"NoData value {value} is outside "
                    f"the range of {self.dtype}: "
                    f"[{minimum}, {maximum}]"
                )

            return self

        # ----------------------------------------------------
        # Floating-point raster datatypes
        # ----------------------------------------------------

        if np.issubdtype(dtype, np.floating):

            if value == "NaN":
                return self

            limits = np.finfo(dtype)

            maximum = float(limits.max)

            if not -maximum <= value <= maximum:
                raise ValueError(
                    f"NoData value {value} is outside "
                    f"the finite range of {self.dtype}"
                )

            # Reject nonzero values that would become zero
            # when converted to the declared raster datatype.
            with np.errstate(under="ignore"):
                converted = dtype.type(value)

            if value != 0 and converted == 0:
                raise ValueError(
                    f"NoData value {value} underflows "
                    f"datatype {self.dtype}"
                )

            return self

        # ----------------------------------------------------
        # Unsupported NoData semantics
        # ----------------------------------------------------

        raise ValueError(
            f"Explicit NoData validation is unsupported "
            f"for datatype {self.dtype}"
        )


class RasterDatasetMeta(BaseModel):
    """Validated metadata for an environmental raster dataset."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    dataset_id: NonEmptyString

    sensor: DatasetSensorType
    modality: SensorModality

    observation_time: AwareDatetime | None = None

    source_path: NonEmptyString
    crs: NonEmptyString

    # Rasterio affine coefficient order:
    # (a, b, c, d, e, f)
    transform: tuple[
        float,
        float,
        float,
        float,
        float,
        float,
    ]

    width_px: PositiveInteger
    height_px: PositiveInteger

    band_count: PositiveInteger

    bands: list[RasterBandMeta] = Field(
        min_length=1
    )

    provenance: DatasetProvenance

    @field_validator("crs")
    @classmethod
    def validate_crs(cls, value: str) -> str:
        """Verify that Rasterio recognizes the CRS."""

        try:
            parsed_crs = CRS.from_user_input(value)

            if not parsed_crs:
                raise ValueError("Empty CRS definition")

        except Exception as exc:
            raise ValueError(
                f"Invalid coordinate reference system: {value}"
            ) from exc

        return value

    @field_validator("transform")
    @classmethod
    def validate_transform(
        cls,
        value: tuple[float, ...],
    ) -> tuple[float, ...]:
        """Validate the six affine coefficients."""

        if not all(math.isfinite(item) for item in value):
            raise ValueError(
                "Affine coefficients must be finite"
            )

        a, b, c, d, e, f = value

        determinant = a * e - b * d

        if not math.isfinite(determinant):
            raise ValueError(
                "Affine determinant must be finite"
            )

        if determinant == 0:
            raise ValueError(
                "Affine transformation must be non-singular"
            )

        return value

    @model_validator(mode="after")
    def validate_band_metadata(self):
        """Verify consistency of band metadata."""

        if len(self.bands) != self.band_count:
            raise ValueError(
                "Band metadata count must match band_count"
            )

        actual_indices = sorted(
            band.band_index
            for band in self.bands
        )

        expected_indices = list(
            range(1, self.band_count + 1)
        )

        if actual_indices != expected_indices:
            raise ValueError(
                "Band indices must be unique and contiguous "
                "starting at 1"
            )

        return self

    @model_validator(mode="after")
    def validate_sensor_modality(self):
        """Verify known mission and modality combinations."""

        expected_modality = DATASET_SENSOR_MODALITIES.get(
            self.sensor
        )

        if (
            expected_modality is not None
            and self.modality != expected_modality
        ):
            raise ValueError(
                f"{self.sensor.value} requires modality "
                f"{expected_modality.value}"
            )

        return self


# ============================================================
# Legacy compatibility contracts
#
# Retained to preserve existing interfaces and regression tests.
# New environmental modules should use RasterDatasetMeta and
# DatasetProvenance instead of extending these legacy records.
# ============================================================

class SarSceneMeta(BaseModel):
    """Legacy metadata contract for a SAR satellite scene."""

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
    """Legacy axis-aligned image-space geometry contract."""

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
            raise ValueError(
                "x_max must be greater than x_min"
            )

        if self.y_max <= self.y_min:
            raise ValueError(
                "y_max must be greater than y_min"
            )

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
    """Deprecated legacy record retained for compatibility."""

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
    """Research review status."""

    PENDING = "pending"
    REVIEWED = "reviewed"
    INCONCLUSIVE = "inconclusive"


class EvidenceTrace(BaseModel):
    """Deprecated legacy evidence contract."""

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
