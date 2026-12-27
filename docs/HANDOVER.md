# SagarWatch-SAR — Development Handover

Last updated: 2026-12-27

## 1. Source of Truth

`docs/PROJECT_SPEC.md` — Original engineering blueprint v1.0.

The original specification remains unchanged.

Do not introduce unrelated features, silently replace acceptance requirements or modify the project roadmap without explicit approval.

Supporting documentation:

- `docs/PROJECT_STATUS.md`
- `docs/DATASET_VALIDATION.md`
- `docs/HANDOVER.md`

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

`C:\Users\sumit\Projects\sagarwatch-sar`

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

Last completed step: Step 25.

Current step: Step 26 — Documentation consolidation.

Last verified synchronized Git checkpoint:

`617b876`

Commit message:

`docs: record external raster validation and dataset provenance`

At this checkpoint:

- Local and remote Git references matched.
- Working tree was clean.
- 63 regression tests had passed.
- External optical raster validation was documented.
- Original Phase 1 acceptance remained incomplete.

The documentation consolidation commit must be verified after Step 26.

## 5. Recent Development History

| Step | Milestone | Status |
|---|---|---|
| 21 | Raster normalization implementation and verification | Completed |
| 22 | Normalization documentation and Git synchronization | Completed |
| 23 | Original classical baseline review | Unresolved |
| 24 | External optical raster acquisition and inspection | Completed |
| 25 | Dataset validation documentation and Git synchronization | Completed |
| 26 | Project status and handover consolidation | In progress |

Step 23 was not implemented. Subsequent optical validation does not satisfy the original classical baseline requirement.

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
| Total | 63 | 0 |

Recorded execution results:

- Independent normalization tests: 12 passed in 0.55 seconds.
- Full regression after normalization: 63 passed in 0.86 seconds.
- Full regression after external raster validation: 63 passed in 0.81 seconds.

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

`data/raw/validation/RGB.byte.tif`

Validation report:

`docs/DATASET_VALIDATION.md`

Observed properties:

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

`d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4`

Raw raster data is excluded from Git.

The validation report contains provenance, metadata, pixel statistics, reproduction commands and limitations.

The sample is optical imagery, not SAR imagery.

It verifies generic raster readability and metadata inspection only. It does not establish SAR calibration, sensor transfer, detection accuracy or operational performance.

## 10. Verified Git Checkpoints

- `617b876`: External raster validation and dataset provenance.
- `d5e9189`: Normalization milestone synchronization.
- `a10a9ad`: Raster normalization implementation.
- `46c025f`: Raster ingestion milestone documentation.
- `c4a670c`: Windowed raster ingestion with spatial metadata preservation.
- `b310fe3`: Raster tiling and normalization configuration validation.

Earlier history remains available through git log.

## 11. Original Phase 1 Acceptance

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

## 12. Known Limitations

- Raster ingestion tests use synthetic GeoTIFFs.
- Normalization tests use synthetic arrays.
- External optical validation is not SAR validation.
- Project tiler integration with the external sample remains unverified.
- Sensor-specific radiometric calibration is not implemented.
- Source radiometric units must be verified.
- Actual peak memory consumption has not been benchmarked.
- Edge tiles are not padded.
- Cross-record referential integrity is not implemented.
- EvidenceTrace remains a generic research schema.
- Scientific detection performance has not been evaluated.

## 13. Current Assisted Development Scope

The original specification is preserved as a historical and engineering reference.

Current assisted development covers general-purpose software engineering, civilian raster analysis, testing, documentation and reproducibility.

Military target detection, operational surveillance, tracking and tactical alerting implementation remain outside the current assisted development scope.

Any proposed civilian research specification requires explicit user approval.

Do not silently substitute a different project or claim that original acceptance requirements have been met.

## 14. Resume Commands

Run inside VS Code CMD:

    cd /d C:\Users\sumit\Projects\sagarwatch-sar
    .venv\Scripts\activate.bat
    chcp 65001
    git status
    git log --oneline -5
    python --version
    python -m pytest tests -v

Expected regression baseline: 63 passing tests.

Optional external raster integrity verification:

    certutil -hashfile data\raw\validation\RGB.byte.tif SHA256

Compare the resulting checksum with Section 9 of this document.

## 15. Resume Instructions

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

## 16. Next Action

Complete Step 26 documentation synchronization.

Verify the documentation changes and regression baseline, commit the documentation milestone, push it to GitHub and confirm a clean working tree.

No Python implementation changes are required for Step 26.