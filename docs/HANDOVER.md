
# SagarWatch-SAR — Development Handover

Last updated: 2026-12-27

## Source of Truth

docs/PROJECT_SPEC.md — Original blueprint v1.0

Follow the project specification.
Do not introduce unrelated features or frameworks.

## Development Environment

- OS: Windows
- IDE: Visual Studio Code
- Terminal: Command Prompt (CMD), not PowerShell
- Python: 3.12.10
- Virtual environment: .venv
- pytest: 9.2.0
- Repository: C:\Users\sumit\Projects\sagarwatch-sar
- Git branch: main
- Git object format: SHA-1
- GitHub: https://github.com/sumithreddy11/sagarwatch-sar
- Repository visibility: Private

## Development Rules

- Implement one module at a time.
- Explain technical concepts and internal working.
- Test before committing.
- Push verified milestones to GitHub.
- Never fabricate research or performance results.
- Never commit credentials or large datasets.
- Use Google Colab for future GPU training.
- Maintain project status and handover documentation.

## Current Phase

Phase 1 — Data and Scaffold

Completed Step 19: Raster tiler testing.
Step 20: Commit and synchronize raster tiler.

## Completed Components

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

Processing configuration:
- Tile size: 800 pixels
- Overlap: 128 pixels
- Stride: 672 pixels
- Minimum normalization value: -25 dB
- Maximum normalization value: +5 dB

### sar_core/tiler.py

- RasterTile dataclass
- axis_offsets()
- generate_windows()
- iter_raster_tiles()

Features:
- Windowed raster reads
- Overlapping windows
- Partial edge tiles
- Multi-band raster support
- Masked NoData handling
- Window-specific affine transformation
- CRS preservation
- Generator-based incremental reading

## Verified Tests

| Module | Passed |
|---|---:|
| test_schemas.py | 23 |
| test_config.py | 20 |
| test_tiler.py | 8 |
| Total | 51 |

Full suite execution time: 0.82 seconds.
Failures: 0.

## Git Checkpoints

- b310fe3: Processing configuration validation
- 7b053f6: Generated manifest exclusions
- 188ae2b: Initial handover
- f18f1c9: Milestone documentation
- 9266c15: Sensor configuration
- a7419e6: Shared data contracts
- b5477a4: Raw detection schema
- e3d18bf: Bounding box schema
- d5283be: Initial scaffold

Raster tiler commit ID: verify using git log.

## Known Limitations

- All current raster tests use synthetic GeoTIFFs.
- Real satellite product metadata remains unverified.
- Raster normalization is not implemented.
- Source radiometric units must be verified before
  converting pixel values to decibels.
- Actual peak memory consumption is not benchmarked.
- Edge tiles are not padded.
- EvidenceTrace is an initial generic research schema.
- Scientific performance has not been evaluated.

## Next Implementation Step

Step 21 — Raster normalization.

Implement and test generic numerical normalization
using synthetic raster arrays.

Preserve NoData masks, distinguish linear intensity
from already logarithmic data, and avoid assuming
uncalibrated raw values are calibrated backscatter.

## Resume Commands

Run these inside VS Code CMD:

    .venv\Scripts\activate.bat
    git status
    git log --oneline -5
    python -m pytest tests -v

Expected baseline: 51 passing tests.

Review this handover, PROJECT_SPEC.md and
PROJECT_STATUS.md before further implementation.
