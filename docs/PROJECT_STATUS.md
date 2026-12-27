# SagarWatch-SAR — Project Status

Last updated: 2026-12-27

## Current Development Status

- Specification: v1.0
- Current phase: Phase 1 — Data and Scaffold
- Last completed step: Step 25
- Current step: Step 26 — Documentation consolidation
- Last verified synchronized checkpoint: `617b876`
- Phase 1 acceptance: Not satisfied

## Development Environment

| Component | Value |
|---|---|
| Operating system | Windows |
| IDE | Visual Studio Code |
| Terminal | Command Prompt (CMD) |
| Python | 3.12.10 |
| Virtual environment | .venv |
| pytest | 9.2.0 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| Git branch | main |

## Completed Components

### Project Foundation

- Development environment configured.
- Repository scaffold created.
- Git and GitHub repositories configured.
- Core dependencies installed.
- Dependency compatibility verified.
- Import smoke tests passed.
- Original project specification preserved.
- Git exclusions configured.

### Shared Data Contracts

File: `shared/schemas.py`

- SensorType
- SarSceneMeta
- BoundingBox
- RawDetection
- ReviewStatus
- EvidenceTrace

### Configuration Management

File: `shared/config.py`

- SensorProfile
- SensorRegistry
- load_sensor_profiles()
- TilingConfig
- NormalizationConfig
- ProcessingConfig
- load_processing_config()

Configuration files:

- `configs/sensor_profiles.yaml`
- `configs/thresholds.yaml`

### Raster Ingestion and Tiling

File: `sar_core/tiler.py`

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

File: `sar_core/normalization.py`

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

Numerical conversion does not constitute sensor-specific radiometric calibration.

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

## External Raster Validation

Completed: 2026-12-27

Validation report: `docs/DATASET_VALIDATION.md`

An external optical GeoTIFF was acquired from the public Rasterio test dataset to independently verify general raster readability, metadata inspection and masked pixel access.

| Parameter | Observed value |
|---|---|
| Filename | RGB.byte.tif |
| Local directory | data/raw/validation/ |
| File size | 1,745,956 bytes |
| Raster format | GeoTIFF |
| Width | 791 pixels |
| Height | 718 pixels |
| Bands | 3 |
| Data type | uint8 |
| CRS | EPSG:32618 |
| NoData | 0 |
| Total spatial pixels | 567,938 |
| Total band-pixel values | 1,703,814 |
| Valid band-pixel values | 1,148,458 |
| Masked band-pixel values | 555,356 |
| Valid fraction | 67.40% |
| Masked fraction | 32.60% |
| Minimum valid value | 1 |
| Maximum valid value | 255 |
| Mean valid value | 60.617016 |

SHA-256:

`d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4`

Verified:

- External raster download.
- GeoTIFF readability.
- Metadata inspection.
- CRS and affine metadata availability.
- Masked pixel access.
- Pixel statistics.
- SHA-256 checksum generation.
- Raw dataset Git exclusion.
- Regression suite stability.

This optical sample is not a SAR product. It does not establish sensor compatibility, radiometric correctness or scientific detection performance.

The project tiler has not yet been independently exercised against this external sample.

## Verification Results

Verification date: 2026-12-27

| Test module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| Total | 63 | 0 |

Independent normalization testing: 12 passed in 0.55 seconds.

Regression testing after normalization: 63 passed in 0.86 seconds.

Regression testing after external raster validation: 63 passed in 0.81 seconds.

All recorded tests passed in the Windows Python 3.12.10 virtual environment.

## Original Phase 1 Acceptance Audit

Reference: Section 9 of `docs/PROJECT_SPEC.md`, version 1.0.

| Requirement | Status |
|---|---|
| Repository setup | Completed |
| Shared data contracts | Completed |
| Raster tiler | Completed |
| Classical baseline | Pending |
| Bhoonidhi access | Unverified |
| GFW token activation | Unverified |
| EOS-04 dataset acquisition | Pending |
| LS-SSDD dataset acquisition | Pending |
| EOS-04 metadata inspection | Pending |
| Coastal quick-look validation | Pending |

Original requirements satisfied: 3 of 10.

This count represents individually enumerated requirements, not development effort or overall project completion.

Additional configuration, normalization and optical validation work is recorded separately and does not replace the original acceptance criteria.

## Phase Status

| Phase | Status |
|---|---|
| Phase 1 — Data and Scaffold | Incomplete |
| Phase 2 — Baseline and Ablations | Not started |
| Phase 3 — DL Training and ONNX | Not started |
| Phase 4 — AIS Fusion and Transfer | Not started |
| Phase 5 — Serving and Packaging | Not started |

## Verified Git Checkpoints

| Commit | Milestone |
|---|---|
| b310fe3 | Processing configuration validation |
| c4a670c | Windowed raster ingestion |
| 46c025f | Raster ingestion documentation |
| a10a9ad | Raster normalization implementation |
| d5e9189 | Raster normalization milestone synchronization |
| 617b876 | External raster validation and provenance documentation |

## Known Limitations

- Raster ingestion unit tests use synthetic GeoTIFFs.
- Normalization tests use synthetic numerical arrays.
- External validation uses an optical raster.
- Real SAR product metadata remains unverified.
- Sensor-specific radiometric calibration is not implemented.
- Source radiometric units must be verified.
- Edge tiles are not padded.
- Peak memory consumption has not been benchmarked.
- Cross-record referential integrity is not implemented.
- Scientific detection performance has not been evaluated.
- Original Phase 1 acceptance criteria remain unsatisfied.

## Current Development Boundary

The original specification remains unchanged.

Current assisted development is limited to general-purpose software engineering, civilian raster analysis, testing, documentation and reproducibility.

Operational military detection, tracking and surveillance capabilities remain outside the current assisted implementation scope.

No original requirement is considered satisfied by an unrelated substitute.

## Next Milestone

- Synchronize project status and handover documentation.
- Verify the existing regression baseline.
- Preserve the original specification.
- Review and obtain approval for any proposed scope revision before further development.

## Development Constraints

- Preserve `docs/PROJECT_SPEC.md`.
- Do not silently modify the roadmap.
- Implement one approved module at a time.
- Test before committing.
- Use Windows and VS Code CMD.
- Use Python 3.12.10 in .venv.
- Never commit credentials or large datasets.
- Never fabricate experimental or performance results.
- Never claim unverified acceptance milestones.