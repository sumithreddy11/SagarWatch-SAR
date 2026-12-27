# Research & Design Decisions: Environmental Dataset Preparation (Step 31)

**Feature**: `specs/001-env-dataset-prep`  
**Date**: 2026-12-27

## Decision 1: Backward-Compatible SAR + Optical Sensor Profiles

- **Decision**: Extend `SensorProfile` in `shared/config.py` with an explicit `modality: SensorModality` field that defaults to `SensorModality.SAR` when omitted (preserving existing `configs/sensor_profiles.yaml` entries and all 20 legacy tests in `tests/test_config.py`). Broaden `name` to accept `SensorType | DatasetSensorType`, make `radar_band` optional (required for `sar`, forbidden for `optical`), and forbid `supported_polarizations` on `optical` profiles. Add `spectral_bands` (optional list of strings) for optical profiles.
- **Rationale**: Reuses existing `SensorModality` and `DatasetSensorType` from `shared/schemas.py`, avoids duplicating a second registry loader, keeps `schema_version: "1.0"` and all existing YAML configs working untouched, and rejects cross-modality mismatches explicitly.
- **Alternatives considered**:
  - Separate `OpticalSensorRegistry` class: rejected as unnecessary architectural complexity and duplication (Constitution Principle IX).
  - Breaking change to `configs/sensor_profiles.yaml` schema version: rejected to preserve backward compatibility (Constitution Principle V).

## Decision 2: Streaming SHA-256 Integrity Verification Module

- **Decision**: Add a small, focused module `shared/integrity.py` using only Python stdlib (`hashlib`, `pathlib`) and Pydantic (`BaseModel`) to compute streaming SHA-256 digests (`compute_sha256`), verify a local file against an expected `DatasetProvenance.sha256` (`verify_file_integrity`), and return a structured `IntegrityCheckResult` without raising fabricated metadata on missing files.
- **Rationale**: `shared/schemas.py` currently validates SHA-256 syntax only (documented limitation in `docs/PROJECT_STATUS.md` Section 13). Streaming reads keep memory bounded for large satellite rasters with zero new dependencies.
- **Alternatives considered**:
  - Shelling out to `certutil`: rejected for testability and portability across unit tests.
  - Adding a hashing dependency: rejected as unnecessary (stdlib `hashlib` is sufficient).

## Decision 3: Version-Controlled Dataset Manifest Location & Format

- **Decision**: Store version-controlled dataset manifest records under `data/manifests/` as JSON (matching `RasterDatasetMeta` / `DatasetProvenance` Pydantic JSON serialization), while keeping raw imagery strictly under `data/raw/` (already excluded by `.gitignore`).
- **Rationale**: Aligns directly with `docs/PROJECT_SPEC.md` v2.0 Section 6.3 and Section 11 (`data/manifests/`), keeps raw data out of Git, and allows direct validation with existing `shared/schemas.py` contracts.
- **Alternatives considered**:
  - Storing manifests inside `data/raw/`: rejected because `data/raw/` is ignored by Git and would lose version-controlled provenance.

## Decision 4: Public Sentinel-1 GRD SAR Dataset Access Strategy

- **Decision**: Document the Sentinel-1 GRD SAR acquisition plan and manifest template targeting a compact coastal surface water extent observation (e.g., Chilika Lagoon or Sundarbans subset, India) via official public Copernicus/open-access sources without committing credentials. Because full Copernicus Data Space / ASF downloads may require user-managed accounts or exceed practical automated download size without user credentials in this sandboxed environment, Step 31 separates code/manifest/verification readiness from credentialed download and reports any access/network boundary transparently.
- **Rationale**: Strictly honors Constitution Principles VI (scientific integrity), VII (never commit credentials), and IX (minimal complexity). Never fabricates a download or checksum.
