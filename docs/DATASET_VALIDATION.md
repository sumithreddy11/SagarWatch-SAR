
# Dataset Validation Report

## 1. Validation Overview

- Project: SagarWatch-SAR
- Phase: 1 — Data and Scaffold
- Validation date: 2026-12-27
- Implementation checkpoint: d5e9189
- Dataset category: External optical raster
- Validation status: Passed for general raster compatibility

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

## 6. Verification Results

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

## 7. Regression Testing

Command:

    python -m pytest tests -q

Observed result:

    63 passed in 0.81s

| Test module | Passed |
|---|---:|
| test_schemas.py | 23 |
| test_config.py | 20 |
| test_tiler.py | 8 |
| test_normalization.py | 12 |
| Total | 63 |

## 8. Reproduction Commands

Run from the repository root using Windows CMD.

    mkdir data\raw\validation

    curl.exe -L --fail "https://raw.githubusercontent.com/rasterio/rasterio/main/tests/data/RGB.byte.tif" -o data\raw\validation\RGB.byte.tif

    rio info data\raw\validation\RGB.byte.tif

    certutil -hashfile data\raw\validation\RGB.byte.tif SHA256

    git check-ignore -v data/raw/validation/RGB.byte.tif

    python -m pytest tests -q

Compare the generated checksum against the recorded value.

## 9. Git Data Management

The downloaded raster is excluded by the existing
.gitignore rule:

    data/raw/

The raster itself must not be committed.

Only the validation documentation is version controlled.

## 10. Limitations

- The validated dataset is optical imagery, not SAR imagery.
- SAR radiometric calibration has not been verified.
- SAR-specific normalization was not applied.
- The project's tiler was not exercised against this file.
- Peak memory consumption was not benchmarked.
- No scientific detection performance was evaluated.
- Original SAR dataset acquisition requirements remain pending.
- The classical baseline milestone remains pending.
- Phase 1 acceptance criteria have not been fully satisfied.

## 11. Conclusion

External optical GeoTIFF acquisition, metadata inspection,
pixel reading, NoData handling and dataset provenance
recording were successfully demonstrated.

All 63 existing regression tests passed.

This report establishes general raster compatibility
through Rasterio. It does not establish SAR-specific
scientific or operational performance.
