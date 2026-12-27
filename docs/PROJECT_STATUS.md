## Milestone: Raster normalization

Status: Completed
Date: 2026-12-27

### Implemented components

- sar_core/normalization.py
- normalize_raster()
- tests/test_normalization.py

### Implemented capabilities

- Explicit linear intensity and decibel input modes.
- Linear intensity to decibel conversion.
- Configurable decibel clipping.
- Normalization to uint8 in the range 0–255.
- NoData mask preservation.
- Non-finite value handling.
- Negative linear intensity rejection through masking.
- Multi-band array support.
- Original input preservation.

### Verification results

| Test module | Passed | Failed |
|---|---:|---:|
| test_schemas.py | 23 | 0 |
| test_config.py | 20 | 0 |
| test_tiler.py | 8 | 0 |
| test_normalization.py | 12 | 0 |
| Total | 63 | 0 |

Independent normalization tests: 0.55 seconds.
Full regression suite: 0.86 seconds.

### Verification environment

- Operating system: Windows
- Python: 3.12.10
- Virtual environment: .venv
- Testing framework: pytest 9.2.0
- Terminal: VS Code CMD

### Known limitations

- Tests use synthetic raster arrays.
- Sensor-specific radiometric calibration is not implemented.
- Real satellite product radiometric units remain unverified.
- No scientific detection performance has been established.