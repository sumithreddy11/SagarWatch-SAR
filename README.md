# SagarWatch-SAR

**Civilian Multi-Sensor Satellite Imagery Analysis for Coastal Environmental Monitoring** (`docs/PROJECT_SPEC.md` v2.0).

## Capabilities

- **Ingestion & Provenance (`shared/`, `sar_core/`)**: Pydantic v2 data contracts, SAR + optical sensor registry (`configs/environmental_sensor_profiles.yaml`), streaming SHA-256 integrity verification, windowed GeoTIFF tiling, and dB/linear normalization.
- **Environmental Analysis (`environmental_analysis/`)**: SAR backscatter water mapping (Otsu & fixed dB), optical NDWI/MNDWI water mapping, NDVI vegetation assessment, coastal land-cover classification, metadata-aware Sentinel-2 BOA reflectance conversion, bi-temporal change detection, and headless Matplotlib quicklooks.
- **Evaluation & ML (`evaluation/`, `models/`)**: Confusion-matrix metrics (IoU, Dice, Precision, Recall, F1, Cohen's Kappa) with strict NoData exclusion, latency/memory benchmarking, and spatial-block `LogisticWaterSegmenter` with JSON export/reload.
- **API & Reporting (`api/`, `scripts/`)**: Atomic JSON `ResultsStore`, stdlib REST JSON API (`api/service.py`), standalone HTML + Markdown scientific reports (`api/reporting.py`), `Dockerfile`, and GitHub Actions CI (`.github/workflows/ci.yml`).

## Quickstart (Windows CMD, Python 3.12.10)

```cmd
.venv\Scripts\activate.bat
python -m pytest tests -q
python -m scripts.run_pipeline --mode all --output-dir outputs/pipeline
```

## Verified Chilika Lagoon Results (Real Public Imagery)

- **Bi-temporal Sentinel-2 L2A (`2024-03-02` → `2024-12-27`, `2048x2048` @ 10 m, `EPSG:32645`)**: `water_area_t1=278.2099 km²`, `water_area_t2=279.2290 km²`, `net_change=+1.0191 km²`, `ndvi_mean_delta=-0.0510`.
- **Cross-sensor Sentinel-1 RTC (`2024-12-20`) vs Sentinel-2 L2A (`2024-12-27`)**: `sar_water_area=285.3814 km²`, `optical_water_area=279.3497 km²`, `IoU=0.9143`, `F1=0.9552`, `Kappa=0.8627`.

## Known Limitations

- `docker` is not installed in the current Windows environment; clean-container build/run and remote GitHub Actions CI execution remain unverified.
- `SCL == 6` comparisons measure internal Sen2Cor product-level agreement, not independent ground-truth accuracy.
- Raw datasets (`data/raw/`) and temporary SAS tokens are excluded from Git. See [docs/ACCEPTANCE_AUDIT.md](docs/ACCEPTANCE_AUDIT.md) for the full 5-phase audit.
