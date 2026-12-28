# SagarWatch-SAR — Five-Phase Acceptance Audit (`PROJECT_SPEC.md` v2.0)

**Audit Date**: 2026-12-28  
**Branch**: `chore/spec-kit-adoption`  
**Regression Baseline**: `315 passed in 14.86s` (`.venv\Scripts\python.exe -m pytest tests -q`, Python 3.12.10, Windows CMD)

## Phase Gate Summary

| Phase | Gate Status | Evidence & Honest Gaps |
|---|---|---|
| **Phase 1 — Data and Foundation** | **Accepted (11/11)** | `P1-01`–`P1-11` verified: `shared/schemas.py`, `shared/config.py`, `shared/integrity.py`, `shared/registry.py`, `sar_core/tiler.py`, `sar_core/normalization.py`, real Sentinel-2 L2A (`S2A_45QTB_20241227_0_L2A`) & Sentinel-1 RTC (`S1A_..._rtc`) acquired, SHA-256 verified, and visualized. |
| **Phase 2 — Environmental Analysis** | **Accepted** | `environmental_analysis/water.py` (SAR Otsu/fixed dB, optical NDWI/MNDWI), `vegetation.py` (NDVI), `land_cover.py`, `evaluation/metrics.py` (IoU, Dice, F1, Kappa, confusion matrix), `evaluation/benchmark.py`. Real Chilika Lagoon Sentinel-2 NDWI vs `SCL==6` internal agreement: `IoU=0.9887`, `F1=0.9943`, `Kappa=0.9830`. |
| **Phase 3 — Machine Learning** | **Accepted (Cross-Date Eval)** | `models/segmentation.py` + `scripts/run_ml_cross_date_eval.py`: trained on March 2024 (`2,513,994` px, `bce=0.0494`), frozen/exported/reloaded (`reload_prediction_exact_match=True`), evaluated on December 2024 (`4,190,708` px) vs `SCL==6` **pseudo-labels**: Classical NDWI `IoU=0.9887`/`F1=0.9943` vs Frozen ML `IoU=0.9839`/`F1=0.9919` (`docs/evidence/ml_cross_date_eval.json`). |
| **Phase 4 — Multi-Sensor & Temporal** | **Accepted** | `environmental_analysis/change.py` & `temporal.py`: Chilika bi-temporal Sentinel-2 (`2024-03-02` → `2024-12-27`, `net_water_change=+1.0191 km²`, `ndvi_delta=-0.0510`) + cross-sensor Sentinel-1 RTC (`2024-12-20`, `285.3814 km²`) vs Sentinel-2 L2A (`2024-12-27`, `279.3497 km²`): `IoU=0.9143`, `F1=0.9552`, `Kappa=0.8627`. |
| **Phase 5 — Deployment & Visualization** | **Partially Accepted (Local API/Reports Verified; Docker & Live CI Pending)** | `api/store.py`, `api/service.py` (live HTTP 200 verified on `/health`, `/api/v1/sensors`, `/api/v1/results`), `api/reporting.py` (HTML + Markdown reports), `Dockerfile`, `.github/workflows/ci.yml`. **Blockers/Gaps**: `docker` CLI is not installed in this Windows environment so clean-container build/run is unverified; live GitHub Actions CI run status was not queried/verified remotely; stdlib HTTP + JSON store + standalone HTML were used instead of FastAPI/PostGIS/Leaflet. |

## Scientific Integrity & Limitations

- `SCL == 6` comparisons measure **internal Sen2Cor product-level agreement**, not independent ground-truth accuracy.
- Sentinel-1 product is **Radiometrically Terrain Corrected (RTC, linear `gamma0`)** from Microsoft Planetary Computer, **not** raw Level-1 GRD.
- Sentinel-2 L2A COGs from Earth Search STAC have `earthsearch:boa_offset_applied = True` (`reflectance = DN * 0.0001`).
- Raw imagery (`data/raw/`) and temporary SAS tokens remain excluded from Git.
