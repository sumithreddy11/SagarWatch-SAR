# Implementation Plan: Environmental Dataset Preparation (Step 31)

**Branch**: `chore/spec-kit-adoption` (active feature: `specs/001-env-dataset-prep`) | **Date**: 2026-12-27 | **Spec**: [spec.md](file:///c:/Users/sumit/Projects/sagarwatch-sar/specs/001-env-dataset-prep/spec.md)

## Summary

Deliver Step 31 (`P1-03` configuration compatibility and `P1-08` environmental dataset preparation readiness) by:
1. Extending `SensorProfile` in `shared/config.py` backward-compatibly for SAR and optical environmental missions with explicit cross-modality validation guards, and documenting optical entries in `configs/sensor_profiles.yaml`.
2. Adding a lightweight, stdlib-backed streaming SHA-256 integrity verification module (`shared/integrity.py`) to close the documented syntax-only checksum gap.
3. Adding a version-controlled dataset manifest template and Sentinel-1 GRD SAR acquisition documentation under `data/manifests/` (raw data strictly excluded under `data/raw/`), plus validating the existing `RGB.byte.tif` fixture through the new integrity checker without treating it as the scientific dataset.

## Technical Context

**Language/Version**: Python 3.12.10 in `.venv` (Windows CMD only)  
**Primary Dependencies**: Existing only — Pydantic 2.14.4, PyYAML, Rasterio 1.5.2, GDAL 3.12.2, NumPy 2.5.5, pytest 9.2.0 (stdlib `hashlib`, `pathlib`)  
**Storage**: Version-controlled YAML configs (`configs/`) and JSON manifests (`data/manifests/`); raw imagery excluded under `data/raw/`  
**Testing**: `pytest` (baseline: `269 passed in 2.85s`)  
**Target Platform**: Windows (CMD)  
**Constraints**: Zero new dependencies; preserve all existing public contracts and legacy tests; no credentials or raw datasets in Git; no fabricated downloads or checksums

## Constitution Check

| Principle | Status | Notes |
|---|---|---|
| I. Authoritative Roadmap & Civilian Scope | PASS | Derived from `docs/PROJECT_SPEC.md` v2.0 (`P1-03`, `P1-08`, `FR-01`–`FR-03`). Civilian environmental scope only. |
| II. Preserve Completed Work & Git History | PASS | Reuses `shared/schemas.py` and preserves all existing `shared/config.py` interfaces and YAML entries. |
| III. Modular, Test-Driven Development | PASS | Write targeted unit tests for config modality validation and streaming SHA-256 integrity before implementation. |
| IV. Single Approved Milestone Delivery | PASS | Bounded strictly to Step 31; no Phase 2–5 bundling. |
| V. Backward Compatibility | PASS | `SensorProfile.modality` defaults to `SensorModality.SAR`; all 20 legacy `test_config.py` tests stay green. |
| VI. Scientific Integrity & Provenance | PASS | Actual checksum verification implemented; no fabricated dataset downloads or metrics. |
| VII. Security & Repository Hygiene | PASS | No credentials or raw rasters committed; manifests only under `data/manifests/`. |
| VIII. Verification, Docs & Phase Gates | PASS | Targeted tests → full regression → status/handover update before committing. |
| IX. Minimal Complexity | PASS | Zero new dependencies; one small helper module (`shared/integrity.py`) and focused config update. |

## Project Structure (Step 31 Touched Files)

```text
configs/
  sensor_profiles.yaml          # Add Sentinel-2 / Landsat-8 optical profiles (keep SAR entries unchanged)
shared/
  config.py                     # Backward-compatible SAR + optical SensorProfile validation
  integrity.py                  # NEW: streaming SHA-256 compute_sha256 & verify_file_integrity
data/
  manifests/
    README.md                   # Acquisition & provenance guide (Sentinel-1 GRD SAR primary target)
    rgb_byte_fixture.json       # Verified fixture manifest (software test only, not scientific dataset)
tests/
  test_config_modality.py       # NEW: SAR/optical modality compatibility & rejection tests
  test_integrity.py             # NEW: streaming SHA-256 & missing/mismatch integrity tests
```

## Verification Strategy

1. Run targeted tests: `.venv\Scripts\python.exe -m pytest tests/test_config_modality.py tests/test_integrity.py -v`
2. Verify existing legacy tests: `.venv\Scripts\python.exe -m pytest tests/test_config.py -v`
3. Run full regression suite: `.venv\Scripts\python.exe -m pytest tests -q` (must be >= 269 passed, 0 failed)
4. Check `git status`, `git diff --check`, and verify no raw imagery or secrets are staged.
