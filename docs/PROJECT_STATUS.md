# Project Status

SagarWatch-SAR v2.0.0 is a complete research prototype for civilian coastal environmental monitoring. All five phases of [PROJECT_SPEC.md](PROJECT_SPEC.md) v2.0 are accepted; the evidence is in the [acceptance audit](ACCEPTANCE_AUDIT.md).

| Phase | Status |
| --- | --- |
| 1. Data and foundation | Accepted |
| 2. Environmental analysis | Accepted |
| 3. Machine learning | Accepted, evaluated against pseudo-labels |
| 4. Multi-sensor and temporal analysis | Accepted |
| 5. Deployment and visualization | Accepted, with a simpler stack than first proposed |

## Tests

| Environment | Expected result |
| --- | --- |
| With the local satellite datasets | 316 passed |
| Fresh clone, without the datasets | 306 passed, 10 skipped |

The 10 skipped tests read real Sentinel-1, Sentinel-2 or Rasterio sample files. Those files are too large for Git, so the tests skip when they are missing.

## Differences from the specification

- The API uses Python's standard library instead of FastAPI.
- Results are stored as JSON instead of in PostgreSQL/PostGIS.
- Maps are standalone HTML reports instead of a Leaflet dashboard.

## Open work

- Evaluate water maps against independent ground truth. Current scores measure agreement with the Sentinel-2 SCL product or between sensors.
- Test Sentinel-1 GRD input. Experiments so far use RTC imagery.
- Review the default SAR clipping range (-25 dB to +5 dB) for each new dataset.
