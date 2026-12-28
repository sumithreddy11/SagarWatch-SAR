# Tasks: Environmental Dataset Preparation (Step 31)

**Input**: Design documents from `specs/001-env-dataset-prep/`  
**Prerequisites**: [spec.md](file:///c:/Users/sumit/Projects/sagarwatch-sar/specs/001-env-dataset-prep/spec.md), [plan.md](file:///c:/Users/sumit/Projects/sagarwatch-sar/specs/001-env-dataset-prep/plan.md), [research.md](file:///c:/Users/sumit/Projects/sagarwatch-sar/specs/001-env-dataset-prep/research.md), [data-model.md](file:///c:/Users/sumit/Projects/sagarwatch-sar/specs/001-env-dataset-prep/data-model.md)  
**Tests**: TDD required by Constitution Principle III (write targeted tests first).

## Phase 1: User Story 1 — SAR & Optical Configuration Compatibility (Priority: P1) 🎯 MVP

**Goal**: Extend sensor configuration backward-compatibly for both SAR and optical civilian environmental missions (`P1-03`).  
**Independent Test**: Run `tests/test_config_modality.py` and legacy `tests/test_config.py`; verify optical profiles pass without radar fields and cross-modality mismatches fail explicitly.

- [x] T001 [P] [US1] Write unit tests for SAR/optical modality validation, legacy SAR defaults, and cross-modality rejection in `tests/test_config_modality.py`
- [x] T002 [US1] Update `SensorProfile` in `shared/config.py` with `data-model.md` fields (`SensorProfile.name`, `SensorProfile.modality`, `SensorProfile.radar_band`, `SensorProfile.supported_polarizations`, `SensorProfile.spectral_bands`) and cross-field validation rules
- [x] T003 [US1] Add optical environmental sensor profiles (`sentinel_2`, `landsat_8`, `landsat_9`) alongside SAR in `configs/environmental_sensor_profiles.yaml` while preserving legacy `configs/sensor_profiles.yaml` unchanged (required by `tests/test_config.py::test_registered_sensors`)
- [x] T004 [US1] Run targeted tests (`tests/test_config_modality.py` and `tests/test_config.py`) and verify green

## Phase 2: User Story 3 — Streaming SHA-256 Integrity Verification (Priority: P2)

**Goal**: Provide reusable, stdlib-backed actual file checksum verification closing the syntax-only SHA-256 limitation (`FR-01`, `FR-03`).  
**Independent Test**: Run `tests/test_integrity.py` covering matching hash, mismatching hash, missing file, invalid expected digest, and streaming multi-chunk reading.

- [x] T005 [P] [US3] Write unit tests for `IntegrityCheckResult`, `compute_sha256`, and `verify_file_integrity` in `tests/test_integrity.py`
- [x] T006 [US3] Implement `IntegrityCheckResult` (`data-model.md`: `file_path`, `exists`, `expected_sha256`, `actual_sha256`, `size_bytes`, `matches`, `reason`), `compute_sha256`, and `verify_file_integrity` in `shared/integrity.py`
- [x] T007 [US3] Run targeted tests (`tests/test_integrity.py`) and verify green

## Phase 3: User Story 2 — Environmental Dataset Manifest & Acquisition Readiness (Priority: P1)

**Goal**: Document the approved Sentinel-1 GRD SAR acquisition plan and create version-controlled manifest artifacts under `data/manifests/` without committing raw data or credentials (`P1-08`).  
**Independent Test**: Validate `data/manifests/rgb_byte_fixture.json` against `shared/schemas.py` (`RasterDatasetMeta`) and verify local fixture checksum via `shared/integrity.py`.

- [x] T008 [P] [US2] Create `data/manifests/README.md` documenting approved Sentinel-1 GRD SAR primary target (compact coastal surface water extent subset), provenance checklist, credential-free rules, and reproduction steps
- [x] T009 [P] [US2] Create `data/manifests/rgb_byte_fixture.json` recording verified `RGB.byte.tif` fixture provenance (marked explicitly as software integration fixture, not scientific dataset)
- [x] T010 [US2] Verify `data/manifests/rgb_byte_fixture.json` parses cleanly via `RasterDatasetMeta` and matches local fixture SHA-256 using `shared/integrity.py`

## Phase 4: Polish, Regression & Documentation Synchronization

**Goal**: Complete verification, update project docs, and leave a clean verified checkpoint.

- [x] T011 Run full regression suite (`.venv\Scripts\python.exe -m pytest tests -q`) and record exact count and timing (`287 passed in 3.19s`)
- [x] T012 Update `docs/PROJECT_STATUS.md` and `docs/HANDOVER.md` resume capsule with Step 31 progress, verified tests, and exact remaining `P1-08` acquisition status
- [x] T013 Review `git status`, `git diff --check`, and ensure zero raw data or secrets are staged

## Dependencies & Execution Order

- `T001` → `T002` → `T003` → `T004` (US1)
- `T005` → `T006` → `T007` (US3) — independent of US1, can run in parallel
- `T008`, `T009` → `T010` (US2; `T010` depends on `T006`)
- `T011` → `T012` → `T013` (after US1, US2, US3 complete)
