# Dataset Validation Report

## 1. Validation Overview

- Project: SagarWatch-SAR
- Phase: 1 — Data and Scaffold
- Validation date: 2026-12-27
- Initial implementation checkpoint: d5e9189
- Integration testing checkpoint: 9b26e4b
- Dataset category: External optical raster
- Validation status: Passed for general raster compatibility and single-window integration

## 2. Dataset Provenance

| Property | Value |
|---|---|
| Dataset | RGB.byte.tif |
| Provider | Rasterio project |
| Format | GeoTIFF |
| Local path | data/raw/validation/RGB.byte.tif |
| File size | 1,745,956 bytes |
| Acquisition method | HTTPS using curl |
| Acquisition date | 2026-12-27 |

Source URL:

https://raw.githubusercontent.com/rasterio/rasterio/main/tests/data/RGB.byte.tif

SHA-256 checksum:

    d7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4

The source URL references a mutable branch.
The checksum identifies the locally validated file.

## 3. Verification Environment

| Component | Version |
|---|---|
| Operating system | Windows |
| Python | 3.12.10 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| pytest | 9.2.0 |
| Virtual environment | .venv |
| Terminal | VS Code CMD |

## 4. Raster Metadata

| Property | Observed value |
|---|---|
| Driver | GTiff |
| Width | 791 |
| Height | 718 |
| Bands | 3 |
| Band interpretation | Red, Green, Blue |
| Data type | uint8 |
| CRS | EPSG:32618 |
| NoData | 0.0 |
| Horizontal resolution | 300.0379266750948 m |
| Vertical resolution | 300.041782729805 m |
| Interleave | Pixel |
| Internal tiling | False |
| Block width | 791 |
| Block height | 3 |
| AREA_OR_POINT | Area |

### Spatial Bounds

| Boundary | Coordinate |
|---|---:|
| Left | 101985.0 |
| Bottom | 2611485.0 |
| Right | 339315.0 |
| Top | 2826915.0 |

### Affine Transformation

    | 300.0379266750948  0.0                101985.0  |
    | 0.0               -300.041782729805  2826915.0 |
    | 0.0                0.0                1.0      |

## 5. Pixel-Level Verification

The raster was read using rasterio.read(masked=True).

| Property | Observed value |
|---|---:|
| Array shape | (3, 718, 791) |
| Spatial pixels | 567938 |
| Total band-pixel values | 1703814 |
| Valid values | 1148458 |
| Masked values | 555356 |
| Valid percentage | 67.40% |
| Masked percentage | 32.60% |
| Minimum valid value | 1 |
| Maximum valid value | 255 |
| Mean valid value | 60.617016033672975 |

Consistency check:

    1148458 + 555356 = 1703814

Result: Passed.

## 6. Initial Verification Results

| Verification | Result |
|---|---|
| External HTTPS download | Passed |
| Local file existence | Passed |
| Rasterio CLI metadata inspection | Passed |
| Rasterio Python metadata inspection | Passed |
| CRS availability | Passed |
| Affine transformation availability | Passed |
| Multi-band raster reading | Passed |
| NoData mask handling | Passed |
| Pixel count consistency | Passed |
| SHA-256 checksum generation | Passed |
| Git exclusion verification | Passed |
| Regression testing | Passed |

Initial regression result:

    63 passed in 0.81s

Initial validation documentation checkpoint:

    617b876

## 7. External Raster Integration Testing

Integration test module:

    tests/test_external_raster.py

Verified implementation checkpoint:

    9b26e4b

The existing raster reader was exercised against the external optical GeoTIFF. Its output was compared with direct Rasterio reads of the same file.

The default tile dimensions exceed the raster dimensions, resulting in a single window covering the complete raster.

### Integration Test Results

| Test | Result |
|---|---|
| test_external_dataset_properties | Passed |
| test_external_single_window | Passed |
| test_external_multiband_preservation | Passed |
| test_external_pixel_consistency | Passed |
| test_external_nodata_preservation | Passed |
| test_external_spatial_metadata | Passed |

Independent test command:

    python -m pytest tests/test_external_raster.py -v

Observed result:

    6 passed in 0.65s

### Verified Integration Properties

- External GeoTIFF readability.
- Single-window dimensions.
- Preservation of three RGB bands.
- Preservation of uint8 data type.
- Consistency of valid pixel values.
- Consistency of NoData masks.
- Preservation of valid and masked pixel counts.
- Preservation of CRS.
- Preservation of affine transformation.

### Fixture Availability

The external dataset is optional.

If the local raster is unavailable, the six external integration tests are skipped.

The original synthetic unit tests do not depend on the external dataset.

No production code or dependency changes were required for this integration milestone.

## 8. Regression Testing

Command:

    python -m pytest tests -q

Latest observed result:

    69 passed in 0.94s

| Test module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| test_external_raster.py | 6 | 0 |
| Total | 69 | 0 |

### Verification History

| Milestone | Passed | Execution time |
|---|---:|---:|
| Normalization regression | 63 | 0.86s |
| Initial external raster validation | 63 | 0.81s |
| Documentation consolidation | 63 | 0.76s |
| External integration tests only | 6 | 0.65s |
| Full integration regression | 69 | 0.94s |

Recorded execution times are individual test-run observations, not formal performance benchmarks.

## 9. Reproduction Commands

Run from the repository root using Windows CMD.

Activate the virtual environment:

    .venv\Scripts\activate.bat

If the external fixture is missing, create the directory and download the file:

    if not exist data\raw\validation mkdir data\raw\validation

    curl.exe -L --fail "https://raw.githubusercontent.com/rasterio/rasterio/main/tests/data/RGB.byte.tif" -o data\raw\validation\RGB.byte.tif

Inspect the metadata:

    rio info data\raw\validation\RGB.byte.tif

Verify file integrity:

    certutil -hashfile data\raw\validation\RGB.byte.tif SHA256

Compare the generated checksum against Section 2.

Verify Git exclusion:

    git check-ignore -v data/raw/validation/RGB.byte.tif

Run the independent integration tests:

    python -m pytest tests/test_external_raster.py -v

Run the complete regression suite:

    python -m pytest tests -q

Expected baseline with the validated fixture available:

    69 passed

Without the external fixture, the expected baseline is:

    63 passed, 6 skipped

The missing-fixture execution path has not yet been independently verified.

## 10. Git Data Management

The downloaded raster is excluded by the existing .gitignore rule:

    data/raw/

The raster itself must not be committed.

Version-controlled validation artifacts include:

- docs/DATASET_VALIDATION.md
- tests/test_external_raster.py

The integration test commit passed Git whitespace validation and was successfully pushed to the main branch.

## 11. Limitations

- The validated dataset is optical imagery, not SAR imagery.
- SAR radiometric calibration has not been verified.
- SAR-specific normalization was not applied.
- External integration testing covers a single window.
- External multi-window integration remains unverified.
- Peak memory consumption was not benchmarked.
- The missing-fixture skip behavior has not been independently exercised.
- No scientific detection performance was evaluated.
- Original SAR dataset acquisition requirements remain pending.
- The classical baseline milestone remains pending.
- Phase 1 acceptance criteria have not been fully satisfied.

## 12. Conclusion

External optical GeoTIFF acquisition, metadata inspection, pixel reading, NoData handling and dataset provenance recording were successfully demonstrated.

The existing generic raster reader was independently exercised against the external optical file.

All six integration tests and all 63 existing tests passed, producing a cumulative regression baseline of 69 passing tests.

These results establish general raster compatibility and single-window optical raster integration.

They do not establish SAR-specific scientific or operational performance.

The original project specification remains unchanged.