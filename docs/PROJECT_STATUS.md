
# SagarWatch-SAR — Project Status

Last updated: 2026-12-27

## Current Phase

Phase 1 — Data and Scaffold

## Development Environment

- Operating system: Windows
- IDE: Visual Studio Code
- Terminal: Command Prompt (CMD)
- Python: 3.12.10
- Virtual environment: .venv
- pytest: 9.2.0
- Git branch: main

## Completed Components

### Project Foundation

- Development environment configured.
- Repository scaffold created.
- Git repository initialized.
- GitHub repository configured.
- Core dependencies installed.
- Dependency compatibility verified.
- Import smoke tests passed.
- Original project specification preserved.
- Git exclusions configured.

### Shared Data Contracts

File: shared/schemas.py

- SensorType
- SarSceneMeta
- BoundingBox
- RawDetection
- ReviewStatus
- EvidenceTrace

### Configuration Management

File: shared/config.py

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

### Raster Ingestion and Tiling

File: sar_core/tiler.py

- RasterTile
- axis_offsets()
- generate_windows()
- iter_raster_tiles()

Implemented capabilities:

- Windowed GeoTIFF reading.
- Overlapping raster tiles.
- Partial edge tiles.
- Multi-band raster support.
- NoData mask preservation.
- Window-specific affine transformations.
- CRS preservation.
- Generator-based incremental reading.

### Raster Normalization

File: sar_core/normalization.py

- InputUnits
- normalize_raster()

Implemented capabilities:

- Explicit linear intensity and decibel input modes.
- Linear intensity to decibel conversion.
- Configurable decibel clipping.
- Scaling to uint8 values between 0 and 255.
- NoData mask preservation.
- NaN and infinity masking.
- Negative linear intensity masking.
- Zero intensity handling using epsilon.
- Multi-band array support.
- Input array preservation.

## Processing Configuration

| Parameter | Value |
|---|---:|
| Tile size | 800 pixels |
| Overlap | 128 pixels |
| Stride | 672 pixels |
| Minimum normalization value | -25 dB |
| Maximum normalization value | +5 dB |
| Numerical epsilon | 1e-12 |
| Normalized output range | 0–255 |

## Verification Results

Verification date: 2026-12-27

| Test module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| Total | 63 | 0 |

Independent normalization testing: 0.55 seconds.

Full regression testing: 0.86 seconds.

All tests passed in the Windows Python 3.12.10
virtual environment.

## Phase 1 Progress

| Deliverable | Status |
|---|---|
| Development environment | Completed |
| Repository scaffold | Completed |
| Shared data contracts | Completed |
| Sensor configuration | Completed |
| Processing configuration | Completed |
| Raster ingestion | Completed |
| Raster tiling | Completed |
| Raster normalization | Completed |
| Classical baseline | Pending |
| Dataset acquisition | Pending |
| External data access | Pending verification |
| Real raster metadata validation | Pending |
| Phase 1 acceptance gate | Pending |

## Known Limitations

- Raster ingestion tests use synthetic GeoTIFFs.
- Normalization tests use synthetic numerical arrays.
- Real satellite metadata remains unverified.
- Sensor-specific radiometric calibration is not implemented.
- Source radiometric units must be verified.
- Edge tiles are not padded.
- Peak memory consumption has not been benchmarked.
- Cross-record referential integrity is not implemented.
- Scientific detection performance has not been evaluated.

## Next Milestone

- Synchronize the verified normalization milestone.
- Review remaining Phase 1 implementation requirements.
- Complete remaining Phase 1 deliverables in specification order.
- Acquire and validate research datasets.

## Development Constraints

- Follow docs/PROJECT_SPEC.md.
- Implement one module at a time.
- Test before committing.
- Use Windows and VS Code CMD.
- Use Python 3.12.10 in .venv.
- Use Google Colab for future GPU training.
- Never commit credentials or large datasets.
- Never fabricate experimental or performance results.
