
# SagarWatch-SAR

## Project Specification and Engineering Blueprint

**Multi-Sensor Satellite Imagery Analysis for Coastal Environmental Monitoring**

| Property | Value |
|---|---|
| Specification version | 2.0 |
| Revision date | 2026-12-27 |
| Project category | Civilian geospatial research |
| Development approach | Modular, test-driven engineering |
| Primary language | Python |
| Repository | sagarwatch-sar |
| Previous specification | docs/archive/PROJECT_SPEC_v1.0.md |
| Migration checkpoint | 9e5964c |

---

## 1. Executive Summary

SagarWatch-SAR is a civilian geospatial research platform designed to process satellite imagery, assess coastal environmental conditions, quantify environmental changes and produce reproducible scientific outputs.

The platform combines optical and Synthetic Aperture Radar (SAR) imagery for environmental research, with particular emphasis on surface water extent, vegetation, coastal land cover and long-term environmental change.

The project integrates geospatial software engineering, image processing, machine learning, scientific evaluation, backend development and reproducible deployment.

All reported scientific and engineering results must originate from documented experiments.

---

## 2. Problem Statement

Coastal environments experience continuous changes caused by seasonal variation, flooding, erosion, vegetation changes, urban development and other natural or human-induced processes.

Satellite imagery provides repeatable observations of these environments. However, differences in spatial resolution, coordinate systems, acquisition conditions, cloud coverage and sensor characteristics complicate consistent analysis.

A reproducible processing platform is required to:

- Validate heterogeneous satellite raster products.
- Preserve spatial metadata throughout processing.
- Handle missing and invalid observations.
- Generate environmental classification maps.
- Quantify changes between observations.
- Evaluate results against independent reference datasets.
- Present scientific results through accessible visualizations.

---

## 3. Project Objectives

### 3.1 Primary Objectives

- Develop a modular geospatial raster processing foundation.
- Support documented optical and SAR environmental datasets.
- Estimate surface water extent.
- Perform coastal land-cover analysis.
- Assess vegetation and environmental changes.
- Compare observations across acquisition dates.
- Evaluate environmental classification accuracy.
- Generate reproducible scientific reports.
- Deploy an accessible environmental analysis platform.

### 3.2 Engineering Objectives

- Maintain clear module boundaries.
- Implement validated configuration management.
- Preserve coordinate reference systems and spatial transformations.
- Support incremental raster processing.
- Maintain automated unit and integration tests.
- Document dataset provenance.
- Measure processing latency and memory consumption.
- Support reproducible execution environments.
- Maintain version-controlled documentation.

### 3.3 Scope Boundaries

The project is exclusively intended for civilian environmental research.

Excluded applications include:

- Military target detection.
- Vessel identification or tracking.
- Operational maritime surveillance.
- AIS association and vessel intelligence.
- Tactical alerting.
- Military decision-support systems.

Environmental analysis outputs must describe environmental features and aggregate environmental changes rather than individual vessels or operational targets.

---

## 4. System Architecture

```mermaid
flowchart TD
    A[Public Environmental Satellite Datasets]
    B[Dataset Registry and Provenance]
    C[Raster Ingestion and Validation]
    D[Preprocessing and Quality Control]
    E[Environmental Analysis]
    F[Scientific Evaluation]
    G[Environmental Results Store]
    H[REST API]
    I[Interactive Environmental Dashboard]
    J[Scientific Reports]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> G
    G --> H
    H --> I
    G --> J
```

### 4.1 Dataset Layer

Responsible for dataset acquisition, provenance, licensing, integrity verification and metadata registration.

### 4.2 Processing Layer

Responsible for raster ingestion, masking, spatial metadata preservation, normalization and environmental preprocessing.

### 4.3 Environmental Analysis Layer

Responsible for surface water mapping, land-cover classification, vegetation assessment and environmental change analysis.

### 4.4 Scientific Evaluation Layer

Responsible for reference-data comparison, accuracy assessment, uncertainty reporting and reproducibility.

### 4.5 Presentation Layer

Responsible for environmental maps, aggregate statistics, scientific reports and documented API access.

---

## 5. Technology Stack

| Layer | Proposed technologies |
|---|---|
| Core language | Python 3.12 |
| Numerical processing | NumPy |
| Raster processing | Rasterio, GDAL |
| Data validation | Pydantic |
| Configuration | YAML |
| Vector geospatial processing | GeoPandas, Shapely, PyProj |
| Image processing | SciPy, scikit-image |
| Machine learning | PyTorch |
| Model portability | ONNX, ONNX Runtime |
| Scientific visualization | Matplotlib |
| Backend | FastAPI |
| Database | PostgreSQL, PostGIS |
| Interactive maps | Leaflet, GeoJSON |
| Testing | pytest |
| Version control | Git, GitHub |
| Continuous integration | GitHub Actions |
| Deployment | Docker |

Technologies listed here are planned unless explicitly recorded as implemented in PROJECT_STATUS.md.

New dependencies must be introduced only when required.

---

## 6. Dataset Strategy

### 6.1 Candidate Environmental Datasets

| Dataset | Category | Intended application |
|---|---|---|
| Sentinel-1 | SAR | Environmental surface water analysis |
| Sentinel-2 | Multispectral optical | Water, vegetation and land-cover analysis |
| Landsat | Multispectral optical | Long-term environmental change |
| JRC Global Surface Water | Reference dataset | Surface water comparison |
| ESA WorldCover | Reference dataset | Land-cover comparison |
| Rasterio RGB.byte.tif | Optical test fixture | Software integration testing |

Dataset availability, licensing, product compatibility and reference suitability must be verified before use.

### 6.2 Dataset Provenance

Every acquired research dataset must record:

- Dataset identifier.
- Provider.
- Source URL.
- Acquisition date.
- Observation date.
- Sensor and product type.
- Processing level.
- Spatial resolution.
- Coordinate reference system.
- Raster dimensions.
- Band descriptions.
- NoData representation.
- File checksum.
- Applicable license.
- Known quality limitations.

### 6.3 Dataset Management

Raw datasets must remain excluded from Git.

Dataset manifests, acquisition documentation, integrity checksums and reproducible processing instructions may be version controlled.

Credentials and access tokens must never be committed.

### 6.4 Existing Validation Fixture

The existing Rasterio RGB.byte.tif fixture is retained for general software integration testing.

Its successful validation does not establish compatibility with scientific satellite products or environmental classification accuracy.

---

## 7. Functional Requirements

### FR-01 — Dataset Registration

Register environmental datasets with validated provenance and metadata.

### FR-02 — Raster Ingestion

Read supported geospatial raster files and preserve spatial metadata.

### FR-03 — Data Quality Validation

Identify missing values, invalid observations and unsupported metadata.

### FR-04 — Raster Preprocessing

Prepare environmental raster observations using documented, sensor-appropriate preprocessing methods.

### FR-05 — Environmental Water Mapping

Generate environmental surface water classification maps.

### FR-06 — Land-Cover Analysis

Produce environmental land-cover classifications using documented class definitions.

### FR-07 — Vegetation Assessment

Calculate suitable vegetation indicators from compatible optical imagery.

### FR-08 — Environmental Change Analysis

Compare spatially compatible observations across documented acquisition dates.

### FR-09 — Scientific Evaluation

Evaluate environmental outputs using appropriate independent reference datasets.

### FR-10 — Environmental Visualization

Display environmental classification maps, aggregate statistics and temporal comparisons.

### FR-11 — Scientific Reporting

Generate reports containing dataset provenance, processing configuration, evaluation results and limitations.

### FR-12 — Reproducible Execution

Support documented execution of the environmental analysis workflow.

---

## 8. Non-Functional Requirements

### 8.1 Reliability

- Invalid inputs must produce understandable errors.
- Missing datasets must not silently produce fabricated results.
- Existing verified behavior must remain protected by regression tests.

### 8.2 Maintainability

- Separate processing, evaluation and presentation responsibilities.
- Use descriptive identifiers and documented interfaces.
- Avoid unnecessary framework dependencies.

### 8.3 Reproducibility

- Record dataset identifiers and checksums.
- Record processing configurations.
- Record dependency versions.
- Record experiment settings and evaluation procedures.

### 8.4 Performance

- Measure execution time using documented workloads.
- Measure memory consumption using reproducible procedures.
- Do not claim performance improvements without comparative measurements.

### 8.5 Security

- Keep credentials outside source control.
- Validate external inputs.
- Avoid exposing local filesystem paths or secrets through public interfaces.

### 8.6 Scientific Integrity

- Distinguish measured results from expected results.
- Document reference-data limitations.
- Avoid unsupported accuracy claims.
- Report failed experiments and known limitations.

---

## 9. Development Roadmap

### Phase 1 — Data and Foundation

**Objective**

Establish a verified general-purpose raster foundation and acquire a suitable civilian environmental research dataset.

**Deliverables**

- Repository and development environment.
- Civilian-compatible shared data contracts.
- Validated configuration management.
- Raster ingestion and tiling.
- Numerical normalization.
- Synthetic unit tests.
- External optical integration tests.
- Dataset provenance documentation.
- Environmental research dataset acquisition.
- Scientific raster metadata validation.
- Environmental raster visualization.

**Acceptance Criteria**

| ID | Acceptance requirement |
|---|---|
| P1-01 | Repository and development environment verified |
| P1-02 | Shared data contracts reviewed for civilian compatibility |
| P1-03 | Configuration management validated |
| P1-04 | Raster ingestion and tiling unit tests passed |
| P1-05 | Numerical normalization unit tests passed |
| P1-06 | External optical raster integration tests passed |
| P1-07 | Dataset provenance and Git exclusions verified |
| P1-08 | At least one suitable civilian environmental satellite dataset acquired |
| P1-09 | Environmental dataset metadata and integrity validated |
| P1-10 | Environmental raster visualization successfully generated |
| P1-11 | Regression suite passed and documentation synchronized |

**Exit Gate**

All Phase 1 acceptance requirements must be verified and documented.

### Phase 2 — Environmental Analysis

**Objective**

Implement and evaluate interpretable environmental analysis methods.

**Deliverables**

- Environmental water classification.
- Optical vegetation indicators.
- Environmental land-cover analysis.
- Reference-data preparation.
- Scientific evaluation module.
- Environmental visualization outputs.
- Baseline experiment report.

**Acceptance Criteria**

- At least one environmental analysis method implemented.
- Relevant reference data documented.
- Classification results evaluated quantitatively.
- Environmental outputs visualized.
- Processing limitations documented.
- Unit and integration tests passed.

**Exit Gate**

A reproducible environmental baseline experiment with measured scientific results.

### Phase 3 — Machine Learning

**Objective**

Develop and evaluate machine learning methods for environmental segmentation.

**Deliverables**

- Environmental training dataset preparation.
- Documented training and validation partitions.
- Environmental segmentation model.
- Training configuration.
- Evaluation results.
- Model export.
- Reproducible inference workflow.

**Acceptance Criteria**

- Training and evaluation datasets documented.
- Data leakage controls documented.
- Model evaluation performed on held-out environmental observations.
- Results compared with the Phase 2 baseline.
- Model export and inference compatibility verified.
- Experiments reproducible from recorded configurations.

**Exit Gate**

A verified environmental segmentation model with documented evaluation results.

### Phase 4 — Multi-Sensor Environmental Analysis

**Objective**

Compare environmental observations across compatible sensors and acquisition dates.

**Deliverables**

- Multi-sensor environmental dataset registry.
- Spatial compatibility validation.
- Environmental temporal comparison.
- Aggregate environmental change statistics.
- Uncertainty assessment.
- Multi-sensor research report.

**Acceptance Criteria**

- Dataset compatibility and limitations documented.
- Environmental comparisons performed on compatible observations.
- Environmental change statistics generated.
- Uncertainty and reference limitations reported.
- Reproducible evaluation completed.

**Exit Gate**

A documented environmental comparison experiment with reproducible scientific outputs.

### Phase 5 — Deployment and Visualization

**Objective**

Package the verified environmental analysis platform into a reproducible application.

**Deliverables**

- REST API.
- Environmental results storage.
- Interactive environmental maps.
- Scientific reporting interface.
- Docker deployment configuration.
- Continuous integration.
- Final technical documentation.

**Acceptance Criteria**

- API interfaces documented and tested.
- Environmental results accessible through the application.
- Visualization outputs verified.
- Deployment reproduced in a clean environment.
- Continuous integration checks passed.
- Final limitations and scientific results documented.

**Exit Gate**

A demonstrable civilian environmental research platform with reproducible deployment instructions.

---

## 10. Scientific Evaluation

### 10.1 Classification Metrics

| Metric | Purpose |
|---|---|
| Intersection over Union (IoU) | Spatial overlap with reference classes |
| Dice coefficient | Spatial agreement |
| Precision | Correct positive classifications |
| Recall | Coverage of reference positives |
| F1-score | Combined precision and recall |
| Confusion matrix | Class-specific error analysis |

Metric selection must match the environmental task and available reference data.

### 10.2 Environmental Measurements

Potential outputs include:

- Surface water area.
- Vegetation coverage.
- Environmental land-cover proportions.
- Changes in environmental class area.
- Aggregate temporal environmental statistics.

Area measurements must use an appropriate spatial reference and documented measurement methodology.

### 10.3 Engineering Measurements

- Processing execution time.
- Peak memory consumption.
- Input and output data sizes.
- Test execution results.
- Deployment reproducibility.

### 10.4 Experimental Integrity

No numerical performance targets are claimed as achieved in this specification.

Quantitative results must be obtained experimentally and recorded with their methodology.

---

## 11. Proposed Repository Structure

```text
sagarwatch-sar/
├── configs/
├── shared/
├── sar_core/
├── environmental_analysis/
├── evaluation/
├── models/
├── api/
├── dashboard/
├── scripts/
├── tests/
├── data/
│   ├── raw/
│   ├── manifests/
│   └── processed/
├── docs/
│   ├── archive/
│   │   └── PROJECT_SPEC_v1.0.md
│   ├── PROJECT_SPEC.md
│   ├── PROJECT_STATUS.md
│   ├── HANDOVER.md
│   └── DATASET_VALIDATION.md
├── .github/
│   └── workflows/
├── .gitignore
└── README.md
```

This is a proposed target structure, not a claim that all directories currently exist.

Existing reusable modules should remain in their current locations unless an approved migration requires changes.

Legacy components must be reviewed for compatibility with the civilian specification before further use.

---

## 12. Testing Strategy

### 12.1 Unit Testing

Validate individual functions, configuration models and data contracts.

### 12.2 Integration Testing

Validate interactions between modules and supported external environmental datasets.

### 12.3 Regression Testing

Run the existing verified suite after implementation changes.

### 12.4 Scientific Validation

Evaluate environmental analysis results against appropriate reference observations.

### 12.5 Deployment Testing

Verify documented execution and application deployment in a clean environment.

### 12.6 Existing Test Baseline

| Module | Verified passing tests |
|---|---:|
| test_schemas.py | 23 |
| test_config.py | 20 |
| test_tiler.py | 8 |
| test_normalization.py | 12 |
| test_external_raster.py | 6 |
| Total | 69 |

Last recorded regression execution:

```text
69 passed in 1.14s
```

This baseline predates the completed v2.0 migration.

Existing tests do not automatically establish compliance with revised civilian data contracts.

---

## 13. Development Workflow

Every implementation milestone must follow this sequence:

1. Review the current specification.
2. Identify the next approved incomplete requirement.
3. Explain the proposed implementation.
4. Implement one module at a time.
5. Run independent tests.
6. Run regression tests.
7. Review changes.
8. Update relevant documentation.
9. Commit verified changes.
10. Push to GitHub.
11. Verify repository synchronization.

Phase transitions require documented acceptance verification.

Provide complete replacement files instead of scattered code patches.

Preserve the established Windows CMD development workflow.

---

## 14. Development Environment

| Component | Current value |
|---|---|
| Operating system | Windows |
| IDE | Visual Studio Code |
| Terminal | Command Prompt |
| Python | 3.12.10 |
| Virtual environment | .venv |
| pytest | 9.2.0 |
| Rasterio | 1.5.2 |
| GDAL | 3.12.2 |
| NumPy | 2.5.5 |
| Git branch | main |

Local repository:

```text
C:\Users\sumit\Projects\sagarwatch-sar
```

Remote repository:

https://github.com/sumithreddy11/sagarwatch-sar

Google Colab may be considered for future environmental model training if local computational resources are insufficient.

---

## 15. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Incompatible raster products | Validate metadata and product documentation |
| Missing observations | Preserve masks and report coverage limitations |
| Cloud contamination | Use appropriate optical quality information |
| Reference-data disagreement | Document reference limitations and uncertainty |
| Dataset changes | Record source identifiers and checksums |
| Excessive memory consumption | Measure resource usage and validate processing behavior |
| Data leakage | Document independent training and evaluation partitions |
| Dependency conflicts | Introduce dependencies incrementally |
| Unsupported scientific claims | Require measured and reproducible results |
| Scope drift | Require approval before roadmap changes |

---

## 16. Expected Final Deliverables

- Version-controlled source code.
- Environmental dataset provenance records.
- Tested raster processing modules.
- Environmental analysis methods.
- Scientific evaluation results.
- Environmental segmentation model.
- Environmental visualization application.
- Reproducible deployment configuration.
- Technical architecture documentation.
- Scientific research report.
- Project demonstration instructions.

---

## 17. Migration from Specification v1.0

The previous specification is preserved unchanged at:

```text
docs/archive/PROJECT_SPEC_v1.0.md
```

The archived specification is historical and is no longer the active development roadmap after approval and synchronization of version 2.0.

Archive verification confirmed that the content matches the original committed specification after line-ending normalization.

The following existing work is retained:

- Repository history.
- Development environment.
- Configuration infrastructure.
- Generic raster ingestion.
- Generic numerical normalization.
- Existing automated tests.
- External optical raster validation.
- Dataset provenance documentation.

Shared data contracts and legacy project components require a civilian compatibility review.

Original v1.0 acceptance criteria must not be represented as completed merely because the project scope has changed.

The revised Phase 1 acceptance audit must be conducted separately.

### 17.1 Preliminary Phase 1 Migration Audit

| ID | Requirement | Preliminary status |
|---|---|---|
| P1-01 | Repository and environment | Prior evidence available |
| P1-02 | Civilian data contract review | Pending |
| P1-03 | Configuration management | Prior evidence available |
| P1-04 | Raster ingestion and tiling | Prior evidence available |
| P1-05 | Numerical normalization | Prior evidence available |
| P1-06 | External optical integration | Prior evidence available |
| P1-07 | Dataset provenance and Git exclusions | Prior evidence available |
| P1-08 | Environmental dataset acquisition | Pending |
| P1-09 | Environmental dataset validation | Pending |
| P1-10 | Environmental visualization | Pending |
| P1-11 | Final regression and synchronization | Pending |

Six of eleven revised requirements have preliminary supporting evidence.

This is not a final acceptance assessment or a measure of total engineering effort.

---

## 18. Definition of Done

An implementation milestone is complete only when:

- Its approved functional requirements are satisfied.
- Relevant tests pass.
- Regression results are recorded.
- Known limitations are documented.
- Changes are committed and synchronized.
- No unverified scientific claims are introduced.

The complete project is finished only when all five revised phase acceptance gates have been satisfied.

---

## 19. Specification Governance

This document is the active engineering specification for the civilian SagarWatch-SAR project following migration approval and synchronization.

Future changes require explicit approval and a documented revision history.

| Version | Date | Description |
|---|---|---|
| 1.0 | See archived specification | Original engineering blueprint |
| 2.0 | 2026-12-27 | Civilian environmental research scope and revised acceptance criteria |

---

End of specification.
