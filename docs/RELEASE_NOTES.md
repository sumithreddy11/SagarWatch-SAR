# SagarWatch-SAR v2.0 — Release Notes & Reproducible Demonstration Guide

**Branch**: `chore/spec-kit-adoption` | **Date**: 2026-12-28 | **Regression**: `316 passed in 23.06s`

## Release Summary

- **Phase 1–4**: Complete civilian coastal environmental monitoring pipeline (Pydantic v2 contracts, SAR/optical config, streaming SHA-256 integrity, windowed GeoTIFF tiling, SAR dB/linear normalization, optical NDWI/MNDWI/NDVI, coastal land cover, spatial-block `LogisticWaterSegmenter`, bi-temporal & cross-sensor change detection).
- **Phase 5 (Technology-Stack Deviations)**: Implemented with zero-extra-dependency Python stdlib `ThreadingHTTPServer` (`api/service.py`), atomic JSON `ResultsStore` (`api/store.py`), and standalone HTML + Markdown reports (`api/reporting.py`) instead of FastAPI, PostgreSQL/PostGIS, and Leaflet/GeoJSON.

## Reproducible Demonstration (Windows CMD)

```cmd
.venv\Scripts\activate.bat
python -m pytest tests -q
python -m scripts.run_pipeline --mode all --output-dir outputs/pipeline
python -m api.service --host 127.0.0.1 --port 8000
```

## Remaining Limitations

- `SCL == 6` comparisons and cross-sensor SAR–optical agreement (`IoU=0.9143`) do not substitute for independent ground-truth accuracy.
- GitHub Actions CI verified on commit `d382315` (Push `52224955042`, PR `52224961703`: all 4 jobs passed, including Docker build, container pipeline, and API smoke tests). `docker` CLI remains absent on the local Windows host.
