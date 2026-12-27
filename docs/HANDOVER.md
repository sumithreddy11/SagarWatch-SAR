
# SagarWatch-SAR — Development Handover

Last updated: 2026-12-27

## Source of Truth

docs/PROJECT_SPEC.md — Original engineering blueprint v1.0.

Follow the original project specification.
Do not introduce unrelated features or frameworks.
Do not modify the project roadmap without approval.

## Development Environment

- OS: Windows
- IDE: Visual Studio Code
- Terminal: Command Prompt (CMD)
- Python: 3.12.10
- Virtual environment: .venv
- pytest: 9.2.0
- Repository: C:\Users\sumit\Projects\sagarwatch-sar
- Git branch: main
- Git object format: SHA-1
- Repository visibility: Private
- GitHub: https://github.com/sumithreddy11/sagarwatch-sar

## Development Rules

- Implement one module at a time.
- Explain technical concepts and internal working.
- Provide complete replacement files when updating code.
- Avoid unnecessary partial code replacements.
- Test independently before running regression tests.
- Commit only verified implementations.
- Push verified milestones to GitHub.
- Maintain project status and handover documentation.
- Never fabricate research or performance results.
- Never commit credentials or large datasets.
- Use Google Colab for future GPU training.

## Current Phase

Phase 1 — Data and Scaffold

Completed Step 21:
Raster normalization implementation and verification.

Step 22:
Documentation and Git synchronization.

## Implemented Components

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

## Processing Configuration

| Parameter | Value |
|---|---|
| Tile size | 800 pixels |
| Tile overlap | 128 pixels |
| Tile stride | 672 pixels |
| Minimum normalization value | -25 dB |
| Maximum normalization value | +5 dB |
| Normalized output type | uint8 |
| Normalized output range | 0–255 |

## Verified Tests

| Module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| Total | 63 | 0 |

Independent normalization tests: 12 passed in 0.55 seconds.

Full regression suite: 63 passed in 0.86 seconds.

Verification environment:

- Windows
- Python 3.12.10
- pytest 9.2.0
- .venv
- VS Code CMD

## Git Checkpoints

- 46c025f: Raster ingestion milestone documentation.
- b310fe3: Processing configuration validation.
- 7b053f6: Generated manifest exclusions.
- 188ae2b: Initial handover.
- f18f1c9: Milestone documentation.
- 9266c15: Sensor configuration.
- a7419e6: Shared data contracts.
- b5477a4: Raw detection schema.
- e3d18bf: Bounding box schema.
- d5283be: Initial scaffold.

The normalization commit identifier must be verified
using git log after Step 22 synchronization.

## Known Limitations

- Raster ingestion tests use synthetic GeoTIFFs.
- Raster normalization tests use synthetic arrays.
- Sensor-specific radiometric calibration is not implemented.
- Source radiometric units must be verified before
  converting real satellite pixel values to decibels.
- Actual peak memory consumption has not been benchmarked.
- Edge tiles are not padded.
- EvidenceTrace remains a generic research schema.
- Scientific detection performance has not been evaluated.

## Phase 1 Remaining Deliverables

- Classical baseline implementation.
- Research dataset acquisition.
- External data access verification.
- Real satellite product metadata inspection.
- Dataset validation.
- Phase 1 acceptance gate.

## Next Implementation Step

Complete Step 22:

- Review staged changes.
- Commit the verified raster normalization implementation.
- Push the milestone to GitHub.
- Verify the latest Git commit and clean working tree.

After synchronization, review the remaining Phase 1
requirements against docs/PROJECT_SPEC.md.

## Resume Commands

Run inside VS Code CMD:

    .venv\Scripts\activate.bat
    git status
    git log --oneline -5
    python -m pytest tests -v

Expected regression baseline: 63 passing tests.

## Resume Instructions

Before further implementation:

1. Read docs/PROJECT_SPEC.md.
2. Read docs/PROJECT_STATUS.md.
3. Read docs/HANDOVER.md.
4. Verify the latest Git checkpoint.
5. Verify the regression baseline.
6. Continue from the next incomplete roadmap milestone.

Do not claim Phase 1 is complete until its acceptance
requirements have been verified.
