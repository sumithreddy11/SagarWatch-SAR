# Data Model: Environmental Dataset Preparation (Step 31)

**Feature**: `specs/001-env-dataset-prep`  
**Date**: 2026-12-27

## Entities

### 1. `SensorProfile` (updated in `shared/config.py`)

Backward-compatible representation of a civilian satellite sensor entry in `configs/sensor_profiles.yaml`.

| Field | Type | Constraint | Notes |
|---|---|---|---|
| `name` | `SensorType \| DatasetSensorType` | Required | Accepts legacy `SensorType` values and v2.0 `DatasetSensorType` values (`Sentinel-2`, `Landsat-8`, `Landsat-9`, etc.). |
| `agency` | `str` | Required, `min_length=1` | Space agency / provider name. |
| `modality` | `SensorModality` | Optional, defaults to `SensorModality.SAR` | Explicit separation between `sar`, `optical`, and `unknown`. Default preserves existing SAR-only YAML entries. |
| `radar_band` | `Literal["L", "S", "C", "X"] \| None` | Required when `modality == sar`; MUST be `None` when `modality == optical` | Prevents radar metadata on optical sensors. |
| `product_types` | `list[str]` | Default `[]` | Supported product types (e.g., `GRD`, `L2A`, `L2SP`). |
| `product_modes` | `list[str]` | Default `[]` | Supported acquisition modes (e.g., `MRS`, `CRS`, `IW`). |
| `supported_polarizations` | `list[Literal["HH", "HV", "VH", "VV"]] \| None` | Optional; MUST be `None` when `modality == optical` | Radar polarization guard. |
| `spectral_bands` | `list[str]` | Default `[]` | Optical spectral band identifiers (e.g., `B02`, `B03`, `B04`, `B08`); MUST be empty when `modality == sar`. |

**Cross-field validation rules**:
- If `SensorProfile.modality` is `sar` and `SensorProfile.radar_band` is `None` → raise `ValueError`.
- If `SensorProfile.modality` is `sar` and `SensorProfile.spectral_bands` is non-empty → raise `ValueError`.
- If `SensorProfile.modality` is `optical` and `SensorProfile.radar_band` is not `None` → raise `ValueError`.
- If `SensorProfile.modality` is `optical` and `SensorProfile.supported_polarizations` is not `None` → raise `ValueError`.
- Known missions in `DatasetSensorType` (`Sentinel-1`, `EOS-04`, `NISAR`, `Sentinel-2`, `Landsat-8`, `Landsat-9`) MUST match their canonical `SensorModality`.

### 2. `IntegrityCheckResult` (new in `shared/integrity.py`)

Structured, immutable result of checking a local file against an expected SHA-256 digest.

| Field | Type | Constraint | Notes |
|---|---|---|---|
| `file_path` | `str` | Required, non-empty | Inspected local path (relative when inside repo). |
| `exists` | `bool` | Required | `False` when local file is absent. |
| `expected_sha256` | `str` | Required, 64 lowercase hex chars | Normalized expected digest. |
| `actual_sha256` | `str \| None` | `None` if `exists` is `False`, else 64 lowercase hex chars | Computed via streaming SHA-256. |
| `size_bytes` | `int \| None` | `None` if `exists` is `False`, else `>= 0` | Actual file size on disk. |
| `matches` | `bool` | Required | `True` only when `exists` is `True` and `actual_sha256 == expected_sha256`. |
| `reason` | `str` | Required | Clear human-readable status (`ok`, `missing_file`, `checksum_mismatch`). |

### 3. Existing Entities Reused Unchanged

- `shared/schemas.py`: `DatasetSensorType`, `SensorModality`, `DatasetProvenance`, `RasterBandMeta`, `RasterDatasetMeta` (used to validate dataset manifests under `data/manifests/`).
- `shared/config.py`: `SensorRegistry`, `TilingConfig`, `NormalizationConfig`, `ProcessingConfig`, `load_sensor_profiles`, `load_processing_config` (signatures preserved).
