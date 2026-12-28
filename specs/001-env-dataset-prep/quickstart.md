# Quickstart Validation: Environmental Dataset Preparation (Step 31)

Run all commands in Windows CMD from the repository root (`C:\Users\sumit\Projects\sagarwatch-sar`).

## 1. Targeted Verification

```cmd
.venv\Scripts\python.exe -m pytest tests\test_config_modality.py tests\test_integrity.py -v
```

Expected: All new configuration modality and integrity verification tests pass.

## 2. Backward Compatibility Verification

```cmd
.venv\Scripts\python.exe -m pytest tests\test_config.py -v
```

Expected: All 20 legacy configuration tests continue to pass unchanged.

## 3. Full Regression Suite

```cmd
.venv\Scripts\python.exe -m pytest tests -q
```

Expected: Zero failures, >= 269 passing tests (plus all newly added Step 31 tests).

## 4. Validate Manifest & Fixture Integrity

```cmd
.venv\Scripts\python.exe -c "from pathlib import Path; from shared.integrity import verify_file_integrity; r = verify_file_integrity(Path('data/raw/validation/RGB.byte.tif'), 'd7cbe932c7ed74a627706a9e9df99f706df3e5abc7d45a49e9d00677a6b09eb4'); print(r.model_dump())"
```

Expected: `matches: True`, `reason: 'ok'`, `size_bytes: 1745956`.

## 5. Git Hygiene Check

```cmd
git status --short
git diff --check
```

Expected: Only intended config, code, test, manifest, and documentation files changed; zero raw imagery or credentials tracked.
