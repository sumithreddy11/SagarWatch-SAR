# Development Guide

## Principles

1. **Stay in scope.** The project covers civilian environmental research only. Military target detection, vessel tracking, AIS association and tactical alerting are excluded.
2. **Report only measured results.** Every metric must come from a documented, repeatable experiment. Record limitations beside the result.
3. **Track provenance.** Record the provider, source URL, product type, dates, license and SHA-256 checksum of every dataset.
4. **Keep sensors separate.** Never apply SAR decibel normalization to optical imagery.
5. **Stay compatible.** Preserve public interfaces, masks, CRS and affine transforms unless a breaking change is documented.
6. **Keep the repository clean.** Never commit credentials, raw imagery or generated outputs.
7. **Keep it simple.** Add a dependency only when it is needed.

## Workflow

1. Change one module at a time and add tests for expected behaviour, edge cases and failures.
2. Run the tests for that module, then the full suite with `python -m pytest tests -q`.
3. Update the documentation when behaviour or results change.
4. Open a pull request. CI runs the tests, builds the Docker image and checks the API.

## Environment

The project targets Python 3.12. `requirements.txt` lists the direct dependencies, and `requirements-lock.txt` records the exact versions of the original development environment.

## Processing defaults

Values are set in `configs/thresholds.yaml`.

| Parameter | Value |
| --- | ---: |
| Tile size | 800 pixels |
| Tile overlap | 128 pixels |
| SAR clipping range | -25 dB to +5 dB |
| Normalized output | uint8, 0–255 |

## NoData rules

- `None` means that NoData is undefined. NaN is serialized as the string `NaN`.
- Integer NoData must be a whole number within the exact range of its dtype.
- Floating-point NoData must be NaN or a finite value within the dtype range.
- Booleans, infinities and explicit complex NoData values are rejected.
- Processing keeps existing masks and also masks non-finite values and negative linear SAR intensity.
