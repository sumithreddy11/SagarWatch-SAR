# SagarWatch-SAR — Development Handover

Last updated: 2026-12-27

## 0. Resume capsule — read this first

- Active roadmap: `docs/PROJECT_SPEC.md` **v2.0**, civilian coastal environmental research. Version 1.0 is archival only.
- Current phase: Phase 1 — Data and Foundation.
- Completed checkpoints:
  - `dd4a9c0`: Civilian v2.0 specification migration.
  - `d19701e`: Environmental schemas and robust NoData validation.
  - `5d8cad3`: Step 30 documentation synchronization (`main` and `origin/main`).
  - `73d93f2`: Spec Kit 1.5.1 adoption and constitution v1.0.0 (`chore/spec-kit-adoption`).
- Step 31 implementation (`specs/001-env-dataset-prep`, **uncommitted** on `chore/spec-kit-adoption`):
  - Backward-compatible SAR + optical `SensorProfile` validation in `shared/config.py` + `configs/environmental_sensor_profiles.yaml` (legacy `configs/sensor_profiles.yaml` and `tests/test_config.py` untouched).
  - Streaming SHA-256 verification module in `shared/integrity.py` closing the syntax-only checksum gap.
  - Version-controlled manifest structure in `data/manifests/` (`README.md`, `rgb_byte_fixture.json` validated via `RasterDatasetMeta` and matching local SHA-256 `d7cbe932...`).
- Latest verified regression: **315 passed in 14.86s** (`.venv\Scripts\python.exe -m pytest tests -q`, Windows Python 3.12.10, 0 failures).
- Cross-sensor SAR–optical validation (`scripts/acquire_sentinel1_rtc.py`, `scripts/run_cross_sensor_validation.py`):
  - Acquired Planetary Computer Sentinel-1 **RTC** (`S1A_IW_GRDH_1SDV_20241220T001401_20241220T001426_057068_0703B1_rtc`, `VV.tif`, `1,848,858,307` bytes, `CC-BY-4.0`, `EPSG:32645`, `float32`, `nodata=-32768.0`, SHA-256 `912958ffe84d171e48fa46d3b982b561ded2fd195967adaef0f1bf2a5eb95e98`, SAS token excluded).
  - Compared against Sentinel-2 L2A (`2024-12-27`, 7-day gap) over Chilika Lagoon (`2048x2048`): `sar_water_area_km2=285.3814`, `optical_water_area_km2=279.3497`, `sar_vs_optical_iou=0.9143`, `f1=0.9552`, `kappa=0.8627`.
- Phase 4 real-data multi-temporal validation (`environmental_analysis/temporal.py`, `scripts/run_phase4_temporal.py`):
  - Observations: `S2A_45QTB_20240302_0_L2A` (pre-monsoon, 5 bands = `845,767,467` bytes, `0.011526%` cloud) -> `S2A_45QTB_20241227_0_L2A` (post-monsoon, `0.009715%` cloud) over Chilika Lagoon (`2048x2048`, `EPSG:32645`).
  - All 10 SHA-256 checksums, CRS, affine transforms, and radiometric metadata (`scale=0.0001`, `offset=-0.1`) verified. Upstream Copernicus Sentinel Data open-access terms noted vs Earth Search STAC `license='proprietary'` tag.
  - PB 04.00+ `offset=-0.1` yields negative BOA reflectance over dark water (`90.46%` at t1, `87.22%` at t2); NDWI/NDVI computed on unshifted DN (`>0`) to avoid negative-denominator sign inversion.
  - Results (`common_valid_fraction=0.9983`): `water_area_t1_km2=278.2099`, `water_area_t2_km2=279.229`, `net_water_change_km2=+1.0191` (`gain=1.7409`, `loss=0.7218`), `ndvi_mean_t1=0.0765`, `ndvi_mean_t2=0.0255` (`delta=-0.051`), `t1_ndwi_vs_scl_iou=0.9904`, `t2_ndwi_vs_scl_iou=0.989`, `temporal_water_agreement_iou=0.9912`, `elapsed_seconds=4.0537`, `peak_python_memory_mb=595.863`.
  - Reports & change map generated under `outputs/pipeline/sentinel2-chilika-temporal-2024_report.html` / `.md`.
- Remaining open work: Acquire a real Sentinel-1 GRD SAR scene to execute cross-sensor SAR-optical validation (not established by this same-sensor optical temporal experiment).

## 1. Project Identity

Project: SagarWatch-SAR

Active specification: v2.0

Research category: Civilian geospatial research

Objective:

Multi-sensor satellite imagery analysis for coastal
environmental monitoring.

## 2. Source of Truth

Active engineering specification:

    docs/PROJECT_SPEC.md

Historical specification:

    docs/archive/PROJECT_SPEC_v1.0.md

Supporting documentation:

- docs/PROJECT_STATUS.md
- docs/HANDOVER.md
- docs/DATASET_VALIDATION.md

All future implementation must follow specification v2.0.

The archived specification is retained for historical reference.

## 3. Development Environment

| Component | Value |
|---|---|
| Operating system | Windows |
| IDE | Visual Studio Code |
| Terminal | CMD |
| Python | 3.12.10 |
| Virtual environment | .venv |
| pytest | 9.2.0 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| Pydantic | 2.14.4 |
| Git branch | main |
| Git object format | SHA-1 |
| Repository visibility | Private |

Local repository:

    C:\Users\sumit\Projects\sagarwatch-sar

Remote repository:

    https://github.com/sumithreddy11/sagarwatch-sar

## 4. Development Rules

- Work phase by phase.
- Implement one approved module at a time.
- Explain implementation concepts and internal working.
- Provide complete replacement files.
- Avoid unnecessary partial patches.
- Use Windows CMD-compatible commands.
- Test modules independently.
- Run regression tests.
- Review changes before committing.
- Push verified milestones.
- Maintain status and handover documentation.
- Preserve dataset provenance.
- Never fabricate scientific or engineering results.
- Never commit credentials or large datasets.
- Obtain approval before modifying the roadmap.

## 5. Current Checkpoint

Phase 1 — Data and Foundation. Step 29 completed; Step 30 implementation completed, documentation synchronization pending.

Implementation commit: `d19701eedf6a45f713f82aee1b239a1d3856abd2`

Message: `feat: add environmental raster schemas and robust nodata validation`

Committed and pushed on 2026-12-27 at 22:08:38 IST. Local HEAD and origin/main matched and the working tree was clean. Four files changed, 1537 insertions and 10 deletions (443 production additions, 1094 test additions). Staged whitespace checks passed; legacy schema tests, configuration tests, shared/config.py and sensor profiles were unchanged.

This document is prepared before the documentation commit. Its own commit hash must be obtained from Git after committing; do not invent it.

## 6. Specification Migration

The user approved migration to a civilian environmental
research scope.

The original specification was copied to:

    docs/archive/PROJECT_SPEC_v1.0.md

Archive verification results:

| Property | Result |
|---|---|
| Archive bytes | 19816 |
| Original Git bytes | 19547 |
| Archive CRLF count | 269 |
| Git CRLF count | 0 |
| Normalized comparison | True |

The original archive was also verified against the
original working file before replacement.

Git core.autocrlf is true.

No Git line-ending configuration changes were made.

The active specification was replaced with v2.0.

Verified version marker:

    10:| Specification version | 2.0 |

Git whitespace validation passed.

Migration completed and pushed at `dd4a9c029aaa7ba157f927c979085a3bfc897ad9`; final regression: 69 passed in 0.86s. Original and staged archive Git blob IDs matched: `3f03fdc64b7e0cf8f87d37befeee50cd9acbac28`.

## 7. Recent Development History

| Step | Milestone | Status |
|---|---|---|
| 21 | Raster normalization | Completed |
| 22 | Normalization synchronization | Completed |
| 23 | Original baseline review | Historical unresolved requirement |
| 24 | External optical raster acquisition | Completed |
| 25 | Dataset provenance documentation | Completed |
| 26 | Status and handover consolidation | Completed |
| 27 | External optical integration tests | Completed |
| 28 | Integration milestone documentation | Completed |
| 29 | Civilian specification migration | Completed |
| 30 | Civilian data contracts and NoData hardening | Implementation complete; documentation pending |

Step 23 belongs to the archived specification.

It was not implemented and must not be reported
as completed.

## 8. Existing Implemented Components

### shared/schemas.py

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

### shared/config.py

Existing interfaces:

- SensorProfile
- SensorRegistry
- load_sensor_profiles()
- TilingConfig
- NormalizationConfig
- ProcessingConfig
- load_processing_config()

### Configuration Files

- configs/sensor_profiles.yaml
- configs/thresholds.yaml

### sar_core/tiler.py

Existing interfaces:

- RasterTile
- axis_offsets()
- generate_windows()
- iter_raster_tiles()

Verified behavior:

- Windowed raster reading.
- Overlapping windows.
- Partial edge tiles.
- Multi-band support.
- NoData mask preservation.
- CRS preservation.
- Window-specific affine transformations.
- Generator-based incremental reading.

### sar_core/normalization.py

Existing interfaces:

- InputUnits
- normalize_raster()

Verified behavior:

- Explicit linear intensity and decibel input modes.
- Linear intensity to decibel conversion.
- Configurable clipping.
- uint8 normalization.
- NoData mask preservation.
- Non-finite value masking.
- Negative linear intensity masking.
- Multi-band support.
- Non-mutating processing.

Implementation details:

- Numerical epsilon: 1e-12.
- Zero linear intensity is floored using epsilon.
- Negative linear intensity is masked.
- Output values are rounded using numpy.rint.
- Sensor-specific calibration is not performed.

## 9. Processing Configuration

| Parameter | Value |
|---|---|
| Tile size | 800 pixels |
| Overlap | 128 pixels |
| Stride | 672 pixels |
| Minimum normalization value | -25 dB |
| Maximum normalization value | +5 dB |
| Output type | uint8 |
| Output range | 0–255 |

These defaults require scientific suitability review
before use with new environmental datasets.

## 10. Regression Test Baseline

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

## 11. External Dataset Validation

Dataset:

    RGB.byte.tif

Source:

    https://raw.githubusercontent.com/rasterio/rasterio/main/tests/data/RGB.byte.tif

Local path:

    data/raw/validation/RGB.byte.tif

Validation report:

    docs/DATASET_VALIDATION.md

| Property | Value |
|---|---|
| File size | 1745956 bytes |
| Format | GeoTIFF |
| Dimensions | 791 x 718 |
| Bands | 3 |
| Data type | uint8 |
| CRS | EPSG:32618 |
| NoData | 0 |
| Valid band-pixel values | 1148458 |
| Masked band-pixel values | 555356 |

SHA-256:

    d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4

Raw data is excluded from Git.

The source URL references a mutable branch.

The recorded checksum identifies the validated local file.

This dataset is an optical software testing fixture,
not a validated scientific environmental dataset.

## 12. External Integration Tests

File:

    tests/test_external_raster.py

Verified tests:

- test_external_dataset_properties
- test_external_single_window
- test_external_multiband_preservation
- test_external_pixel_consistency
- test_external_nodata_preservation
- test_external_spatial_metadata

The integration tests compare existing raster reader
output with direct Rasterio reads.

The default tile size exceeds the raster dimensions,
resulting in a single window.

All six tests passed.

Expected result with the external fixture:

    269 passed

Expected result without the external fixture:

    263 passed, 6 skipped

The missing-fixture path has not been independently verified.

## 13. Revised Phase 1 Acceptance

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

## 14. Revised Development Roadmap

### Phase 1 — Data and Foundation

Status: In progress.

### Phase 2 — Environmental Analysis

Status: Not started.

### Phase 3 — Machine Learning

Status: Not started.

### Phase 4 — Multi-Sensor Environmental Analysis

Status: Not started.

### Phase 5 — Deployment and Visualization

Status: Not started.

Each phase requires documented acceptance verification.

## 15. Verified Git Checkpoints

- 9e5964c: Integration milestone documentation.
- 9b26e4b: External optical integration tests.
- 3687c8d: Status and handover consolidation.
- 617b876: External raster validation and provenance.
- d5e9189: Normalization synchronization.
- a10a9ad: Raster normalization implementation.
- 46c025f: Raster ingestion documentation.
- c4a670c: Windowed raster ingestion.
- b310fe3: Processing configuration validation.

- dd4a9c0: Civilian specification migration.
- d19701e: Environmental schemas and NoData validation.

## 16. Known Limitations

- SHA-256 syntax validation is not actual file integrity verification.
- Optical configuration integration and sensor profile scientific review remain pending.
- GDAL driver-specific NoData storage and JavaScript integer precision remain unverified.
- Explicit complex NoData is unsupported; ordinary floating-point rounding is permitted.
- Metadata validation does not establish scientific suitability or exhaustive correctness.
- Scientific environmental datasets are not acquired.
- Real SAR product metadata remains unverified.
- Sensor-specific calibration is not implemented.
- Existing normalization defaults require review.
- External integration covers one window.
- External multi-window integration is unverified.
- Missing-fixture skip behavior is unverified.
- Peak memory consumption has not been benchmarked.
- Edge tiles are not padded.
- Cross-record referential integrity is not implemented.
- Environmental classification is not implemented.
- Scientific evaluation results are unavailable.

## 17. Approved Development Scope

The project is exclusively focused on civilian
environmental research.

Approved research areas:

- Surface water extent.
- Coastal land cover.
- Vegetation assessment.
- Environmental change.
- Scientific evaluation.
- Environmental visualization.
- Reproducible deployment.

Military target detection, vessel tracking, operational
surveillance, AIS association and tactical alerting
are excluded from the active specification.

## 18. Resume Commands

Execute in Windows VS Code CMD:

    cd /d C:\Users\sumit\Projects\sagarwatch-sar
    .venv\Scripts\activate.bat
    chcp 65001
    git status
    git log --oneline -5
    python --version
    python -m pytest tests -q

Expected regression baseline:

    269 passed

Verify active specification:

    findstr /n /c:"Specification version" docs\PROJECT_SPEC.md

Expected version:

    2.0

Optional external fixture verification:

    certutil -hashfile data\raw\validation\RGB.byte.tif SHA256

Compare against the recorded checksum.

## 19. Resume Instructions

Before continuing implementation:

1. Read docs/PROJECT_SPEC.md.
2. Read docs/PROJECT_STATUS.md.
3. Read docs/HANDOVER.md.
4. Read docs/DATASET_VALIDATION.md.
5. Verify the current Git checkpoint.
6. Verify the regression baseline.
7. Review the revised Phase 1 acceptance criteria.
8. Continue the next approved incomplete milestone.

Do not repeat completed dataset downloads unnecessarily.

Do not silently modify the specification.

Do not fabricate results or commit identifiers.

Do not declare Phase 1 complete prematurely.

## 20. Immediate Next Action

Close Step 30.

Save both replacement documents, run the full regression suite, review the documentation diff, stage only these two files, verify staged whitespace, commit and push. Verify matching HEAD/origin/main and clean status. Then sign off P1-02.

## 21. Subsequent Milestone

### Proposed Step 31 — Environmental dataset preparation

Review configuration compatibility and select a suitable public civilian environmental dataset for an approved research objective. Verify product type, licensing, provenance and scientific suitability before acquisition. Obtain approval for the dataset and implementation plan before proceeding. Then acquire and validate metadata and actual file integrity, and prepare environmental visualization in subsequent approved milestones. Do not treat the optical software fixture as the scientific dataset.

End of handover.
