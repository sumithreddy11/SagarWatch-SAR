# SagarWatch-SAR — Development Handover

Last updated: 2026-12-27

## 1. Source of Truth

docs/PROJECT_SPEC.md — Original engineering blueprint v1.0.

The original specification remains unchanged.

Do not introduce unrelated features, silently replace acceptance requirements or modify the project roadmap without explicit approval.

Supporting documentation:

- docs/PROJECT_STATUS.md
- docs/DATASET_VALIDATION.md
- docs/HANDOVER.md

## 2. Development Environment

| Component | Value |
|---|---|
| OS | Windows |
| IDE | Visual Studio Code |
| Terminal | Command Prompt (CMD) |
| Python | 3.12.10 |
| Virtual environment | .venv |
| pytest | 9.2.0 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| Git branch | main |
| Git object format | SHA-1 |
| Repository visibility | Private |

Local repository:

    C:\Users\sumit\Projects\sagarwatch-sar

Remote repository:

https://github.com/sumithreddy11/sagarwatch-sar

## 3. Development Rules

- Implement one approved module at a time.
- Explain technical concepts and internal working.
- Provide complete replacement files when updating code.
- Avoid unnecessary partial code replacements.
- Test independently before running regression tests.
- Commit only verified implementations.
- Push verified milestones to GitHub.
- Maintain project status and handover documentation.
- Never fabricate research or performance results.
- Never commit credentials or large datasets.
- Use CMD-compatible commands.
- Obtain approval before changing project scope.

## 4. Current Checkpoint

Current phase: Phase 1 — Data and Scaffold.

Last completed step: Step 27.

Current step: Step 28 — Integration milestone documentation.

Last verified synchronized Git checkpoint:

    9b26e4b

Commit message:

    test: verify external optical raster ingestion and metadata preservation

At this checkpoint:

- Local and remote Git references matched.
- Working tree was clean.
- Git whitespace validation passed.
- Six external integration tests passed.
- All 69 regression tests passed.
- No production code changes were required.
- No additional dependencies were installed.
- Original Phase 1 acceptance remained incomplete.

The documentation commit must be verified after Step 28.

## 5. Recent Development History

| Step | Milestone | Status |
|---|---|---|
| 21 | Raster normalization implementation and verification | Completed |
| 22 | Normalization documentation and Git synchronization | Completed |
| 23 | Original classical baseline review | Unresolved |
| 24 | External optical raster acquisition and inspection | Completed |
| 25 | Dataset validation documentation and Git synchronization | Completed |
| 26 | Project status and handover consolidation | Completed |
| 27 | External optical raster integration testing | Completed |
| 28 | Integration milestone documentation | In progress |

Step 23 was not implemented. Optical validation and integration testing do not satisfy the original classical baseline requirement.

## 6. Implemented Components

### shared/schemas.py

- SensorType
- SarSceneMeta
- BoundingBox
- RawDetection
- ReviewStatus
- EvidenceTrace

### shared/config.py

- SensorProfile
- SensorRegistry
- load_sensor_profiles()
- TilingConfig
- NormalizationConfig
- ProcessingConfig
- load_processing_config()

### configs/

- sensor_profiles.yaml
- thresholds.yaml

### sar_core/tiler.py

- RasterTile
- axis_offsets()
- generate_windows()
- iter_raster_tiles()

Implemented features:

- Windowed raster reading.
- Overlapping windows.
- Partial edge tiles.
- Multi-band raster support.
- Masked NoData handling.
- Window-specific affine transformations.
- CRS preservation.
- Generator-based incremental reading.

### sar_core/normalization.py

- InputUnits
- normalize_raster()

Implemented features:

- Explicit linear intensity and dB input modes.
- Linear intensity to decibel conversion.
- Configurable decibel clipping.
- uint8 normalization.
- Existing NoData mask preservation.
- Non-finite value masking.
- Negative linear intensity masking.
- Multi-band dimensionality preservation.
- Non-mutating input processing.

Implementation decisions:

- Numerical epsilon: 1e-12.
- Zero linear intensity is floored using epsilon.
- Negative linear intensity is masked.
- Output values are rounded using numpy.rint.
- Masked output pixels retain their mask.
- Sensor-specific radiometric calibration is not performed.

## 7. Processing Configuration

| Parameter | Value |
|---|---|
| Tile size | 800 pixels |
| Tile overlap | 128 pixels |
| Tile stride | 672 pixels |
| Minimum normalization value | -25 dB |
| Maximum normalization value | +5 dB |
| Normalized output type | uint8 |
| Normalized output range | 0–255 |

## 8. Verified Tests

| Module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| test_external_raster.py | 6 | 0 |
| Total | 69 | 0 |

Recorded execution results:

- Independent normalization: 12 passed in 0.55 seconds.
- Normalization regression: 63 passed in 0.86 seconds.
- Initial external raster validation: 63 passed in 0.81 seconds.
- Documentation consolidation: 63 passed in 0.76 seconds.
- Independent external integration: 6 passed in 0.65 seconds.
- Latest full regression: 69 passed in 0.94 seconds.

Verification environment:

- Windows
- Python 3.12.10
- pytest 9.2.0
- .venv
- VS Code CMD

## 9. External Dataset Validation

Dataset: RGB.byte.tif

Source:

https://raw.githubusercontent.com/rasterio/rasterio/main/tests/data/RGB.byte.tif

Local path:

    data/raw/validation/RGB.byte.tif

Validation report:

    docs/DATASET_VALIDATION.md

| Property | Value |
|---|---|
| File size | 1,745,956 bytes |
| Format | GeoTIFF |
| Dimensions | 791 × 718 |
| Bands | 3 |
| Data type | uint8 |
| CRS | EPSG:32618 |
| NoData | 0 |
| Valid band-pixel values | 1,148,458 |
| Masked band-pixel values | 555,356 |

SHA-256:

    d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4

Raw raster data is excluded from Git.

The validation report contains provenance, metadata, pixel statistics, reproduction commands, integration results and limitations.

The sample is optical imagery, not SAR imagery.

## 10. External Integration Testing

File:

    tests/test_external_raster.py

Verified tests:

- test_external_dataset_properties
- test_external_single_window
- test_external_multiband_preservation
- test_external_pixel_consistency
- test_external_nodata_preservation
- test_external_spatial_metadata

All six tests passed.

The integration tests compare the existing raster reader output with direct Rasterio reads.

The default tile size exceeds the external raster dimensions, resulting in a single window.

Verified properties include:

- Dataset dimensions and format.
- Multi-band data preservation.
- Valid pixel consistency.
- NoData mask preservation.
- CRS preservation.
- Affine transformation preservation.

The external fixture is optional. Tests are configured to skip when the file is unavailable.

Expected regression baseline with the fixture:

    69 passed

Expected regression baseline without the fixture:

    63 passed, 6 skipped

The missing-fixture path has not been independently verified.

## 11. Verified Git Checkpoints

- 9b26e4b: External optical raster integration testing.
- 3687c8d: Phase 1 status and handover consolidation.
- 617b876: External raster validation and provenance.
- d5e9189: Normalization milestone synchronization.
- a10a9ad: Raster normalization implementation.
- 46c025f: Raster ingestion milestone documentation.
- c4a670c: Windowed raster ingestion.
- b310fe3: Processing configuration validation.

Earlier history remains available through git log.

## 12. Original Phase 1 Acceptance

Reference: Section 9 of the original specification.

| Requirement | Status |
|---|---|
| Repository setup | Completed |
| Shared data contracts | Completed |
| Raster tiler | Completed |
| Classical baseline | Pending |
| Bhoonidhi access | Unverified |
| GFW token activation | Unverified |
| EOS-04 scenes | Pending |
| LS-SSDD dataset | Pending |
| EOS-04 metadata inspection | Pending |
| Coastal quick-look validation | Pending |

Three of ten individually enumerated original requirements are satisfied.

Additional software engineering milestones do not replace outstanding acceptance requirements.

Phase 1 must not be marked complete.

Phase 2 has not started.

## 13. Known Limitations

- Original raster ingestion unit tests use synthetic GeoTIFFs.
- Raster normalization tests use synthetic arrays.
- External optical validation is not SAR validation.
- External integration testing covers a single window.
- External multi-window integration remains unverified.
- Missing-fixture skip behavior remains unverified.
- Sensor-specific radiometric calibration is not implemented.
- Source radiometric units must be verified.
- Actual peak memory consumption has not been benchmarked.
- Edge tiles are not padded.
- Cross-record referential integrity is not implemented.
- EvidenceTrace remains a generic research schema.
- Scientific detection performance has not been evaluated.

## 14. Current Assisted Development Scope

The original specification is preserved as a historical and engineering reference.

Current assisted development covers general-purpose software engineering, civilian raster analysis, testing, documentation and reproducibility.

Military target detection, operational surveillance, tracking and tactical alerting implementation remain outside the current assisted development scope.

Any proposed civilian research specification requires explicit user approval.

Do not silently substitute a different project or claim that original acceptance requirements have been met.

## 15. Resume Commands

Run inside VS Code CMD:

    cd /d C:\Users\sumit\Projects\sagarwatch-sar
    .venv\Scripts\activate.bat
    chcp 65001
    git status
    git log --oneline -5
    python --version
    python -m pytest tests -q

Expected regression baseline with the external fixture:

    69 passed

Independent external integration verification:

    python -m pytest tests/test_external_raster.py -v

Optional external raster integrity verification:

    certutil -hashfile data\raw\validation\RGB.byte.tif SHA256

Compare the resulting checksum with Section 9.

## 16. Resume Instructions

Before further development:

1. Read docs/PROJECT_SPEC.md.
2. Read docs/PROJECT_STATUS.md.
3. Read docs/HANDOVER.md.
4. Read docs/DATASET_VALIDATION.md.
5. Verify the latest Git checkpoint.
6. Verify the regression baseline.
7. Confirm the approved development scope.
8. Continue only with an approved, incomplete milestone.

Do not repeat completed dataset downloads unnecessarily.

Do not invent results, commit identifiers, access credentials or scientific metrics.

Do not claim Phase 1 is complete.

## 17. Next Action

Complete Step 28 documentation synchronization.

Verify documentation changes and the regression baseline, commit the documentation milestone, push it to GitHub and confirm a clean working tree.

No Python implementation changes are required for Step 28.

Subsequent development scope must be confirmed before beginning another implementation milestone.