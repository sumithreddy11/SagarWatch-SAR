# SagarWatch-SAR — Project Status

Last updated: 2026-12-27

## 1. Current Development Status

- Active specification: v2.0
- Project category: Civilian environmental research
- Current phase: Phase 1 — Data and Foundation
- Last completed milestones: Step 29 (`dd4a9c0`), Step 30 (`d19701e` + `5d8cad3`), Spec Kit adoption & constitution v1.0.0 (`73d93f2`)
- Current milestone: Phase 4 real-data multi-temporal optical validation completed (`S2A_45QTB_20240302_0_L2A` -> `S2A_45QTB_20241227_0_L2A`, Chilika Lagoon, Odisha)
- Current branch: `chore/spec-kit-adoption` (`main` / `origin/main` at `5d8cad3`)
- Verified regression: **315 passed in 14.86s** (0 failed, 0 skipped; +1 Sentinel-1 RTC integration test)
- Cross-sensor SAR–optical validation (`outputs/pipeline/chilika-cross-sensor-s1rtc-s2l2a_report.md`): compared Planetary Computer Sentinel-1 **RTC** (`2024-12-20`, `VV` linear `gamma0`, NOT raw GRD; Otsu `-12.463 dB`, `285.3814 km²`) against Sentinel-2 L2A (`2024-12-27`, `NDWI > 0`, `279.3497 km²`) over Chilika Lagoon (`2048x2048`, `EPSG:32645`, 7-day gap): `IoU=0.9143`, `F1=0.9552`, `Kappa=0.8627`.
- Phase 1–4 acceptance: **Verified** (`docs/ACCEPTANCE_AUDIT.md`, `docs/evidence/ml_cross_date_eval.json`).
- Phase 5 acceptance: **Partially verified** — `ResultsStore`, persistent API entrypoint (`python -m api.service`), Markdown/HTML reports, `Dockerfile`, and `.github/workflows/ci.yml` (including Docker pipeline + API smoke tests) verified locally; clean-environment Docker build/run (`docker` CLI absent locally) and private-repo GitHub Actions run `52222414983` (404 unauthenticated) remain unverified from this host.
- Phase 1–4 optical acceptance: Phase 1 (11/11), Phase 2–3 baseline, and Phase 4 same-sensor bi-temporal validation verified (`water_area_t1_km2=278.2099`, `water_area_t2_km2=279.229`, `net_water_change_km2=+1.0191`, `ndvi_mean_delta=-0.051`, `t1_ndwi_vs_scl_iou=0.9904`, `t2_ndwi_vs_scl_iou=0.989`, `temporal_water_agreement_iou=0.9912`)
- Remaining open scope: Cross-sensor SAR-optical comparison (Phase 4 multi-sensor gate) remains pending real Sentinel-1 GRD SAR acquisition; this same-sensor optical experiment does NOT establish cross-sensor validation

Implementation commit: `d19701eedf6a45f713f82aee1b239a1d3856abd2`

Message: `feat: add environmental raster schemas and robust nodata validation`

Committed and pushed on 2026-12-27 at 22:08:38 IST. Local HEAD and origin/main matched and the working tree was clean. Four files changed, 1537 insertions and 10 deletions (443 production additions, 1094 test additions). Staged whitespace checks passed; legacy schema tests, configuration tests, shared/config.py and sensor profiles were unchanged.

This document is prepared before the documentation commit. Its own commit hash must be obtained from Git after committing; do not invent it.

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
| Pydantic | 2.14.4 |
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

File: `shared/schemas.py`

### Environmental contracts (active v2.0)

- `DatasetSensorType`: Sentinel-1, Sentinel-2, Landsat-8, Landsat-9, EOS-04, NISAR and Unknown.
- `SensorModality`: sar, optical and unknown; known missions require their matching modality.
- `DatasetProvenance`: provider, HTTP(S) source URL, timezone-aware download time, SHA-256, optional license/product/processing metadata and limitations.
- `RasterBandMeta`: one-based band index, Rasterio-recognized dtype, optional NoData, name, units and description.
- `RasterDatasetMeta`: identity, sensor/modality, optional timezone-aware observation time, path, CRS, six affine coefficients, positive dimensions, contiguous unique band indices and provenance.

Legacy `SensorType`, `SarSceneMeta`, `BoundingBox`, `RawDetection`, `ReviewStatus` and `EvidenceTrace` remain compatible. The original sensor enum is unchanged; detection-related records are retained only for legacy compatibility, not active development. Existing configuration and legacy tests were not modified.

### NoData numerical policy

- None represents undefined NoData; NaN is serialized as the string `NaN`.
- Integer NoData must be integral and within exact NumPy integer bounds; NaN is rejected.
- Floating NoData must be finite and within dtype bounds, or NaN. Nonzero values that convert to zero are rejected; ordinary rounding is permitted.
- Python and tested NumPy numeric scalars are accepted; booleans and infinities are rejected.
- Explicit complex NoData is unsupported; complex64/complex128 with None are accepted.
- Exact Python integer JSON round trips were verified at signed/unsigned 64-bit boundaries. This does not establish JavaScript or GDAL driver precision.

No new dependencies were introduced. SHA-256 validation checks digest syntax, not file contents. Dataset identity uniqueness and cross-record integrity remain registry responsibilities.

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

| Module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| test_external_raster.py | 6 | 0 |
| test_environmental_schemas.py | 103 | 0 |
| test_nodata_compatibility.py | 48 | 0 |
| test_nodata_edge_cases.py | 49 | 0 |
| **Total** | **269** | **0** |

### Verification history

| Milestone | Observed result |
|---|---|
| Normalization unit tests | 12 passed in 0.55s |
| Normalization regression | 63 passed in 0.86s |
| Initial external validation | 63 passed in 0.81s |
| Documentation consolidation | 63 passed in 0.76s |
| External integration | 6 passed in 0.65s |
| Integration regression | 69 passed in 0.94s |
| Step 28 regression | 69 passed in 0.93s |
| Step 29 preliminary regression | 69 passed in 1.14s |
| Step 29 final regression | 69 passed in 0.86s |
| Initial environmental enum expansion | 1 legacy failure; corrected by separate enum |
| Environmental schema tests | 103 passed in 0.92s |
| Initial environmental regression | 172 passed in 1.13s |
| NoData red phase | 23 failed, 25 passed in 0.73s (intentional defect reproduction) |
| Existing regression during red phase | 172 passed in 1.47s |
| NoData green phase | 48 passed in 0.94s |
| Green regression | 220 passed in 1.10s |
| Cleanup regression | 220 passed in 1.81s |
| Advanced edge cases | 49 passed in 0.54s |
| Final implementation regression | 269 passed in 2.06s |

200 tests were added during Step 30. All 23 reproduced NoData failures were resolved. Counts are not coverage measurements. Without the optional external fixture, the expected baseline is 263 passed, 6 skipped; this path remains unverified.

## 9. Revised Phase 1 Acceptance Audit

Reference: PROJECT_SPEC.md v2.0, Section 9.

| ID | Requirement | Status |
|---|---|---|
| P1-01 | Repository and environment | Prior evidence verified |
| P1-02 | Civilian data contracts | Implementation verified; documentation checkpoint pending |
| P1-03 | Configuration management | Prior evidence verified |
| P1-04 | Raster ingestion and tiling | Prior evidence verified |
| P1-05 | Numerical normalization | Prior evidence verified |
| P1-06 | External optical integration | Prior evidence verified |
| P1-07 | Provenance and Git exclusions | Prior evidence verified |
| P1-08 | Environmental dataset acquisition | Pending |
| P1-09 | Environmental dataset validation | Pending |
| P1-10 | Environmental raster visualization | Pending |
| P1-11 | Final regression and synchronization | Pending |

Six of eleven criteria have prior supporting evidence; P1-02 implementation is verified. After this documentation is committed and synchronized, record seven of eleven (63.6%) as accepted for the current milestone. This is an equally weighted criterion count, not an effort estimate. Phase 1 remains incomplete; P1-11 is a separate final phase gate.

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

| dd4a9c0 | Civilian specification migration |
| d19701e | Environmental schemas and NoData validation |

## 13. Known Limitations

- SHA-256 syntax validation is not actual file integrity verification.
- Optical configuration integration and sensor profile scientific review remain pending.
- GDAL driver-specific NoData storage and JavaScript integer precision remain unverified.
- Explicit complex NoData is unsupported; ordinary floating-point rounding is permitted.
- Metadata validation does not establish scientific suitability or exhaustive correctness.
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

### Close Step 30

Save both replacement documents, run the full regression suite, review the documentation diff, stage only these two files, verify staged whitespace, commit and push. Verify matching HEAD/origin/main and clean status. Then sign off P1-02.

### Proposed Step 31 — Environmental dataset preparation

Review configuration compatibility and select a suitable public civilian environmental dataset for an approved research objective. Verify product type, licensing, provenance and scientific suitability before acquisition. Obtain approval for the dataset and implementation plan before proceeding. Then acquire and validate metadata and actual file integrity, and prepare environmental visualization in subsequent approved milestones. Do not treat the optical software fixture as the scientific dataset.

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
