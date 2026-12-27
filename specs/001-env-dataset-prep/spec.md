# Feature Specification: Environmental Dataset Preparation

**Feature Branch**: `chore/spec-kit-adoption` (active feature tracked via `.specify/feature.json`: `specs/001-env-dataset-prep`)

**Created**: 2026-12-27

**Status**: Approved for Planning

**Master Spec References**: `docs/PROJECT_SPEC.md` v2.0 — Phase 1 requirements `P1-03` (configuration compatibility), `P1-08` (environmental dataset acquisition), and preparation for `P1-09` (metadata and integrity validation); functional requirements `FR-01` (dataset registration), `FR-02` (raster ingestion), and `FR-03` (data quality validation).

**Input**: Step 31 — Environmental dataset preparation: review configuration compatibility, select and approve a suitable public civilian environmental satellite dataset with verified licensing and provenance, and prepare acquisition/registration requirements without bundling later phases.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Verify Configuration Compatibility for Environmental Sensors (Priority: P1)

As a geospatial researcher, I need the project configuration to accurately represent both SAR and optical civilian environmental satellite sensors (and clearly separate sensor-specific processing defaults from generic tiling defaults) so that new environmental datasets can be registered and processed without misapplying SAR parameters to optical imagery.

**Why this priority**: Configuration currently models only radar sensors (`Sentinel-1`, `EOS-04`, `NISAR`) and requires a radar band, blocking accurate representation of optical environmental missions (`Sentinel-2`, `Landsat-8`, `Landsat-9`). Resolving this compatibility gap ensures safe, reproducible dataset preparation before acquiring imagery.

**Independent Test**: Load the updated sensor and processing configuration against both existing SAR entries and candidate optical entries, confirming legacy entries remain valid and invalid/mismatched sensor configurations are rejected with clear errors.

**Acceptance Scenarios**:

1. **Given** the existing SAR sensor registry entries, **When** configuration loading and validation execute, **Then** all existing SAR profiles remain valid and backward-compatible with no regression in existing behavior.
2. **Given** an optical environmental sensor profile (such as `Sentinel-2`, `Landsat-8`, or `Landsat-9`), **When** it is validated, **Then** it is accepted without requiring radar-only attributes, and its modality is explicitly distinguished from SAR.
3. **Given** a configuration mixing incompatible modality attributes (for example, radar polarization on an optical sensor or missing required fields), **When** validation executes, **Then** it fails with a clear, actionable validation error.

---

### User Story 2 - Select and Document an Approved Environmental Research Dataset (Priority: P1)

As a geospatial researcher, I need a documented, approved selection of at least one public civilian environmental satellite dataset—complete with verified source, license, product type, processing level, spatial/temporal coverage, and known limitations—before downloading any raw data, so that all downstream scientific analysis rests on verifiable provenance.

**Why this priority**: `P1-08` requires acquiring at least one suitable civilian environmental dataset. The existing `RGB.byte.tif` fixture is solely for software integration testing and does not satisfy scientific environmental dataset requirements.

**Independent Test**: Review the dataset selection record and manifest schema to verify that every required provenance field from `docs/PROJECT_SPEC.md` v2.0 Section 6.2 is defined, civilian-scope compliant, license-checked, and approved prior to acquisition.

**Acceptance Scenarios**:

1. **Given** the candidate dataset list in `docs/PROJECT_SPEC.md` v2.0 (`Sentinel-1`, `Sentinel-2`, `Landsat`, `JRC Global Surface Water`, `ESA WorldCover`), **When** a dataset is proposed for Step 31, **Then** its provider, official source, license, product type, processing level, spatial resolution, and known limitations are documented prior to approval.
2. **Given** no dataset has been approved yet, **When** Step 31 preparation runs, **Then** no unapproved raw dataset is downloaded and the system clearly identifies approval as a precondition.
3. **Given** an approved dataset candidate, **When** its metadata manifest is prepared, **Then** it explicitly excludes raw imagery from version control and excludes any non-civilian use cases.

---

### User Story 3 - Verify Dataset Integrity and Manifest Registration Readiness (Priority: P2)

As a geospatial researcher, I need a repeatable procedure to verify downloaded file integrity (actual checksum comparison, not syntax validation alone), inspect spatial metadata, and register the dataset manifest so that Step 31 cleanly hands off to `P1-09` validation and `P1-10` visualization.

**Why this priority**: Provenance records are trustworthy only when file checksums are verified against actual local bytes and missing/corrupted files are handled cleanly without fabricating results.

**Independent Test**: Execute integrity and manifest verification against a known fixture file (and against a missing or mismatched-checksum case) and confirm exact pass/fail reporting.

**Acceptance Scenarios**:

1. **Given** an approved local dataset file and recorded checksum, **When** integrity verification runs, **Then** the computed SHA-256 matches the manifest entry or reports a clear mismatch error.
2. **Given** a missing local raw dataset file, **When** verification runs, **Then** it reports the file as unavailable without fabricating metadata or results.

---

### Edge Cases

- What happens when an optical dataset is configured with SAR-specific decibel normalization defaults (`-25 dB` to `+5 dB`)? Processing configuration must not silently treat optical reflectance or DN values as decibel SAR intensity.
- What happens when a legacy configuration file using only radar fields is loaded after configuration updates? Legacy files must remain valid and produce unchanged results.
- What happens when a candidate dataset requires authentication or acceptance of terms? No credentials or access tokens may be stored in version control; any access requirement must be documented as a prerequisite before acquisition.
- What happens when a source URL references a mutable branch or rolling endpoint? The exact product identifier, acquisition timestamp, and SHA-256 checksum must pin the verified local file.
- What happens when a dataset exceeds practical local disk or download size for a single test scene? A bounded coastal area of interest or compact public product subset must be preferred and approved prior to download.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Configuration validation MUST continue supporting all existing SAR sensor profiles and processing defaults without breaking backward compatibility (`P1-03`).
- **FR-002**: Configuration definitions MUST be reviewed and, where approved, extended to represent civilian optical environmental sensors with explicit modality separation from SAR (`P1-03`).
- **FR-003**: Processing defaults MUST clearly distinguish generic raster tiling parameters from sensor-specific normalization parameters so SAR decibel defaults are never silently applied to optical imagery (`P1-03`).
- **FR-004**: Dataset selection documentation MUST specify at least one public civilian environmental satellite dataset covering: dataset identifier, provider, source URL, product type, processing level, spatial resolution, license, intended environmental objective, and known limitations (`P1-08`).
- **FR-005**: The primary environmental dataset for Step 31 MUST be a public, civilian-licensed Sentinel-1 GRD SAR product (or documented open-access coastal subset) recorded with full provenance and checksum verification before downstream use (`P1-08`).
- **FR-006**: The initial coastal research objective MUST be surface water extent monitoring over a compact coastal estuary, lagoon, or wetland subset (preferring an open-access, credential-free source with bounded download size; e.g., Chilika Lagoon or Sundarbans subset, India, if openly accessible without storing credentials).
- **FR-007**: Sensor configuration MUST be extended backward-compatibly to support both SAR and optical civilian environmental sensors with explicit modality separation while preserving all existing legacy SAR profile validations (`P1-03`).
- **FR-008**: Raw downloaded datasets, credentials, and access tokens MUST remain excluded from version control; only manifests, checksums, acquisition documentation, and reproducible verification steps may be committed (`P1-07`, `P1-08`).
- **FR-009**: Integrity verification MUST validate actual local file contents against recorded SHA-256 checksums and report missing or mismatched files clearly without fabricating results (`FR-01`, `FR-03`).
- **FR-010**: Step 31 MUST NOT bundle Phase 2 environmental analysis, Phase 3 machine learning, Phase 4 multi-sensor comparison, or Phase 5 API/dashboard implementation.

### Key Entities

- **Sensor Profile**: Describes a satellite mission's identity, agency, modality (SAR or optical), supported product types/modes, and modality-appropriate metadata attributes.
- **Processing Defaults**: Separates generic spatial tiling settings (tile size, overlap) from modality-specific radiometric settings (such as SAR decibel clipping bounds).
- **Environmental Dataset Manifest**: Version-controlled provenance record capturing dataset identity, provider, source reference, acquisition/observation dates, sensor and product metadata, spatial reference, dimensions, band descriptors, NoData representation, SHA-256 checksum, license, and known limitations.
- **Dataset Integrity Check Result**: Verifiable record of whether a local raw dataset file exists, matches its recorded checksum, and is excluded from version control.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of existing regression tests (currently 269 passing) continue to pass after any approved configuration or manifest changes.
- **SC-002**: 100% of required provenance fields listed in `docs/PROJECT_SPEC.md` v2.0 Section 6.2 are accounted for in the approved dataset manifest template/record.
- **SC-003**: 0 raw imagery files, credentials, or access tokens are tracked in version control.
- **SC-004**: At least 1 approved public civilian environmental satellite dataset is documented with verified license, provenance, and actual file integrity check results once user approvals are granted (completing `P1-08` and preparing `P1-09`).
- **SC-005**: Optical and SAR modality definitions cannot be silently conflated during configuration validation (100% of tested cross-modality mismatch cases produce explicit errors).

## Assumptions

- `docs/PROJECT_SPEC.md` v2.0 remains the authoritative roadmap and is not modified by this feature.
- The existing `RGB.byte.tif` optical software fixture remains retained solely for software integration testing and is not treated as the scientific environmental dataset (`P1-08`).
- Existing environmental Pydantic contracts (`DatasetSensorType`, `SensorModality`, `DatasetProvenance`, `RasterBandMeta`, `RasterDatasetMeta`) in `shared/schemas.py` are reused without rewriting.
- Actual dataset download occurs only after explicit user approval of dataset choice, access requirements (if any), and storage size.
- Environmental raster visualization (`P1-10`) and final Phase 1 gate sign-off (`P1-11`) remain separate subsequent milestones after `P1-08` and `P1-09` are satisfied.
