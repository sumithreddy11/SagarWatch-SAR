
# SagarWatch-SAR — Project Status

Last updated: 2026-12-27

## 1. Current Development Status

- Active specification: v2.0
- Project category: Civilian environmental research
- Current phase: Phase 1 — Data and Foundation
- Last completed milestone: Step 28
- Current milestone: Step 29 — Specification migration
- Last synchronized Git checkpoint: 9e5964c
- Phase 1 acceptance: Incomplete
- Specification migration: In progress

## 2. Project Objective

Develop a reproducible geospatial research platform for coastal
environmental monitoring using optical and SAR satellite imagery.

Primary research areas:

- Surface water extent.
- Coastal land-cover analysis.
- Vegetation assessment.
- Environmental change analysis.
- Scientific evaluation.
- Environmental visualization.

## 3. Specification Management

Active specification:

    docs/PROJECT_SPEC.md

Archived specification:

    docs/archive/PROJECT_SPEC_v1.0.md

The original specification has been preserved.

Archive verification:

| Property | Result |
|---|---|
| Archived file size | 19816 bytes |
| Original Git content size | 19547 bytes |
| Archive CRLF occurrences | 269 |
| Git CRLF occurrences | 0 |
| Normalized content comparison | Identical |
| Specification v2.0 marker | Verified |
| Git whitespace validation | Passed |

The file size difference is attributable to Windows CRLF line endings.

The archived specification is retained for historical reference.

## 4. Development Environment

| Component | Version or value |
|---|---|
| Operating system | Windows |
| IDE | Visual Studio Code |
| Terminal | Command Prompt |
| Python | 3.12.10 |
| Virtual environment | .venv |
| pytest | 9.2.0 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| Git branch | main |

## 5. Existing Implemented Components

### 5.1 Project Foundation

- Repository scaffold.
- Python virtual environment.
- Dependency installation.
- Import verification.
- Git and GitHub configuration.
- Raw dataset exclusions.
- Project documentation.

### 5.2 Shared Data Contracts

File: shared/schemas.py

Existing interfaces:

- SensorType
- SarSceneMeta
- BoundingBox
- RawDetection
- ReviewStatus
- EvidenceTrace

Status:

Implemented under the previous specification.

Civilian compatibility review remains pending.

Legacy detection-related interfaces must not be extended
for operational target detection or tracking.

### 5.3 Configuration Management

File: shared/config.py

Existing interfaces:

- SensorProfile
- SensorRegistry
- load_sensor_profiles()
- TilingConfig
- NormalizationConfig
- ProcessingConfig
- load_processing_config()

Configuration files:

- configs/sensor_profiles.yaml
- configs/thresholds.yaml

Existing configuration validation tests have passed.

Sensor profiles require review before use with new
environmental research datasets.

### 5.4 Raster Ingestion

File: sar_core/tiler.py

Existing interfaces:

- RasterTile
- axis_offsets()
- generate_windows()
- iter_raster_tiles()

Verified capabilities:

- Windowed raster reading.
- Overlapping windows.
- Partial edge tiles.
- Multi-band raster support.
- NoData mask preservation.
- CRS preservation.
- Window-specific affine transformations.
- Generator-based incremental reading.

### 5.5 Raster Normalization

File: sar_core/normalization.py

Existing interfaces:

- InputUnits
- normalize_raster()

Verified capabilities:

- Explicit linear intensity and decibel input modes.
- Linear intensity to decibel conversion.
- Configurable decibel clipping.
- uint8 scaling.
- Existing mask preservation.
- Non-finite value masking.
- Negative linear intensity masking.
- Multi-band array support.
- Non-mutating input processing.

Numerical normalization is not equivalent to
sensor-specific radiometric calibration.

## 6. Existing Processing Configuration

| Parameter | Value |
|---|---:|
| Tile size | 800 pixels |
| Tile overlap | 128 pixels |
| Tile stride | 672 pixels |
| Minimum normalization value | -25 dB |
| Maximum normalization value | +5 dB |
| Numerical epsilon | 1e-12 |
| Normalized output range | 0–255 |

These are existing implementation defaults.

Their scientific suitability for future environmental
datasets has not yet been established.

## 7. External Raster Validation

Validation report:

    docs/DATASET_VALIDATION.md

| Property | Observed value |
|---|---|
| Dataset | RGB.byte.tif |
| Provider | Rasterio project |
| Format | GeoTIFF |
| Local path | data/raw/validation/RGB.byte.tif |
| File size | 1745956 bytes |
| Width | 791 |
| Height | 718 |
| Bands | 3 |
| Data type | uint8 |
| CRS | EPSG:32618 |
| NoData | 0 |
| Spatial pixels | 567938 |
| Total band-pixel values | 1703814 |
| Valid band-pixel values | 1148458 |
| Masked band-pixel values | 555356 |
| Valid percentage | 67.40% |
| Masked percentage | 32.60% |

SHA-256:

    d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4

Verified:

- External dataset acquisition.
- Metadata inspection.
- Pixel reading.
- NoData mask handling.
- File integrity.
- Git exclusion.
- Single-window raster integration.
- Multi-band preservation.
- Pixel consistency.
- Spatial metadata preservation.

The sample is an optical software testing fixture.

It does not satisfy the scientific environmental
dataset acquisition requirement.

## 8. Regression Test Baseline

| Test module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| test_external_raster.py | 6 | 0 |
| Total | 69 | 0 |

### Verification History

| Milestone | Result |
|---|---|
| Independent normalization | 12 passed in 0.55s |
| Normalization regression | 63 passed in 0.86s |
| Initial external validation | 63 passed in 0.81s |
| Documentation consolidation | 63 passed in 0.76s |
| External integration tests | 6 passed in 0.65s |
| Integration regression | 69 passed in 0.94s |
| Step 28 regression | 69 passed in 0.93s |
| Step 29 preliminary regression | 69 passed in 1.14s |

The Step 29 preliminary regression was executed before
the revised specification was confirmed saved.

Final migration regression remains pending.

The external fixture is optional.

Expected result without the external fixture:

    63 passed, 6 skipped

This missing-fixture execution path has not been
independently verified.

## 9. Revised Phase 1 Acceptance Audit

Reference: Section 9 of PROJECT_SPEC.md v2.0.

| ID | Requirement | Status |
|---|---|---|
| P1-01 | Repository and development environment | Prior evidence available |
| P1-02 | Civilian data contract compatibility | Pending |
| P1-03 | Configuration management | Prior evidence available |
| P1-04 | Raster ingestion and tiling | Prior evidence available |
| P1-05 | Numerical normalization | Prior evidence available |
| P1-06 | External optical integration | Prior evidence available |
| P1-07 | Provenance and Git exclusions | Prior evidence available |
| P1-08 | Environmental dataset acquisition | Pending |
| P1-09 | Environmental dataset validation | Pending |
| P1-10 | Environmental raster visualization | Pending |
| P1-11 | Final regression and synchronization | Pending |

Preliminary supporting evidence: 6 of 11 requirements.

This count is not a measure of engineering effort.

Final acceptance requires verification against the
revised specification.

## 10. Revised Phase Status

| Phase | Status |
|---|---|
| Phase 1 — Data and Foundation | In progress |
| Phase 2 — Environmental Analysis | Not started |
| Phase 3 — Machine Learning | Not started |
| Phase 4 — Multi-Sensor Environmental Analysis | Not started |
| Phase 5 — Deployment and Visualization | Not started |

## 11. Candidate Research Datasets

| Dataset | Intended application | Status |
|---|---|---|
| Sentinel-1 | Environmental SAR analysis | Proposed |
| Sentinel-2 | Optical environmental analysis | Proposed |
| Landsat | Long-term environmental changes | Proposed |
| JRC Global Surface Water | Water reference data | Proposed |
| ESA WorldCover | Land-cover reference data | Proposed |
| Rasterio RGB.byte.tif | Software integration | Verified |

Scientific dataset availability, licensing and
product suitability require verification.

## 12. Verified Git Checkpoints

| Commit | Milestone |
|---|---|
| b310fe3 | Processing configuration validation |
| c4a670c | Windowed raster ingestion |
| 46c025f | Raster ingestion documentation |
| a10a9ad | Raster normalization implementation |
| d5e9189 | Normalization synchronization |
| 617b876 | External raster validation |
| 3687c8d | Status and handover consolidation |
| 9b26e4b | External optical integration testing |
| 9e5964c | Integration milestone documentation |

The specification migration commit is pending.

## 13. Known Limitations

- Civilian schema compatibility review remains pending.
- Scientific environmental datasets have not been acquired.
- Real SAR product compatibility remains unverified.
- Sensor-specific radiometric calibration is not implemented.
- Existing normalization defaults require scientific review.
- External integration covers a single window.
- External multi-window integration remains unverified.
- Missing-fixture skip behavior remains unverified.
- Edge tiles are not padded.
- Peak memory consumption has not been benchmarked.
- Cross-record referential integrity is not implemented.
- Environmental classification methods are not implemented.
- Scientific accuracy has not been evaluated.

## 14. Current Development Scope

The approved project direction is civilian environmental research.

All new development must comply with PROJECT_SPEC.md v2.0.

Military target detection, vessel tracking, operational
surveillance and tactical alerting are excluded.

The previous specification remains archived.

No original v1.0 requirement is retroactively considered
completed because of the scope revision.

## 15. Next Milestones

### Step 29 — Complete Specification Migration

- Synchronize PROJECT_STATUS.md.
- Synchronize HANDOVER.md.
- Run final regression tests.
- Verify staged documentation.
- Commit specification migration.
- Push to GitHub.
- Verify repository synchronization.

### Step 30 — Civilian Data Contract Review

- Inspect existing shared schemas.
- Identify reusable environmental interfaces.
- Identify incompatible legacy interfaces.
- Propose civilian-compatible data contracts.
- Preserve verified behavior where appropriate.
- Obtain approval before implementation.

## 16. Development Constraints

- Follow PROJECT_SPEC.md v2.0.
- Preserve the archived original specification.
- Implement one approved module at a time.
- Provide complete replacement files.
- Test before committing.
- Use Windows VS Code CMD.
- Maintain Python 3.12.10 and .venv.
- Never commit credentials or large datasets.
- Never fabricate scientific results.
- Never declare a phase complete without verification.
- Obtain approval before changing project scope.
