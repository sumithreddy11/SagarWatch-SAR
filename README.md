# SagarWatch-SAR

[![CI](https://github.com/sumithreddy11/SagarWatch-SAR/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sumithreddy11/SagarWatch-SAR/actions/workflows/ci.yml)
[![release](https://img.shields.io/badge/release-v2.0.0-blue.svg)](https://github.com/sumithreddy11/SagarWatch-SAR/releases/tag/v2.0.0)

**A satellite imagery processing system that measures how coastal environments change over time.**

SagarWatch-SAR combines Synthetic Aperture Radar (SAR) and multispectral optical imagery to map surface water, assess vegetation and compare coastal conditions across acquisition dates. The system preserves raster metadata, masks invalid observations and records dataset provenance so that experiments can be reproduced. Results are available as maps, statistics, reports and through a JSON API.

The real-data experiments use Sentinel-1 RTC and Sentinel-2 L2A imagery over Chilika Lagoon, Odisha, India. The project is intended for civilian environmental research.

## At a glance

| Area | Verified work |
| --- | --- |
| **Problem** | Compare coastal water and vegetation observations from SAR and optical satellite imagery while retaining spatial metadata and valid-pixel masks |
| **Engineering** | Windowed raster ingestion, dataset checksums and provenance, sensor-specific water mapping, spatially separated model evaluation, JSON API, Docker and CI |
| **Case study** | Chilika Lagoon: Sentinel-2 observations from March and December 2024; Sentinel-1 RTC observation from December 2024 |
| **Measured outcome** | Optical water extent changed from 278.2099 to 279.2290 km² (+1.0191 km²) on the study grid; SAR–optical water-mask IoU was 0.9143 for observations seven days apart |
| **Verification** | 306 passing tests and 10 dataset-dependent skips on a fresh clone; 316 passing tests with the local satellite datasets |

The area change describes these two observations, not a long-term trend. Cross-sensor agreement and model scores use product-derived references; they do not establish independent ground-truth accuracy. See [results](#results) and the [acceptance audit](docs/ACCEPTANCE_AUDIT.md) for methods and limits.

**Try it locally (Python 3.12, Windows CMD):**

```cmd
git clone https://github.com/sumithreddy11/SagarWatch-SAR.git
cd SagarWatch-SAR
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m scripts.run_pipeline --mode sar-demo --output-dir outputs/pipeline
```

Open `outputs/pipeline/sar-software-verification_report.html`. This quick demo uses deterministic synthetic arrays; the [real-data results](#results) come from separately documented experiments. Linux instructions and the API are in [Setup](#setup) and [Run](#run).

**Jump to:** [Results](#results) · [Architecture](#architecture) · [Modules](#modules) · [Run](#run) · [Tests](#tests) · [Limits](#limits)

## Features

| | |
| --- | --- |
| **Checks every dataset** | Records provenance, verifies SHA-256 integrity and validates raster metadata before processing |
| **Preserves spatial information** | Reads rasters in windows, preserves CRS and affine transforms, and excludes NoData |
| **Maps surface water** | Uses SAR backscatter thresholds and optical NDWI/MNDWI indices |
| **Measures vegetation and land cover** | Uses NDVI and coastal land-cover classification |
| **Learns from imagery** | Trains a logistic water segmenter using spatially separated partitions; exports and reloads the frozen model |
| **Measures environmental change** | Compares aligned observations across dates and sensors, reporting water gain, loss and net change |
| **Makes results accessible** | Saves maps, HTML and Markdown reports, and JSON results served through a local HTTP API |

## Architecture

```mermaid
flowchart TB
    S1["Sentinel-1 RTC<br/>SAR imagery"]
    S2["Sentinel-2 L2A<br/>Optical imagery"]
    S1 --> R["Dataset registry<br/>Metadata and SHA-256"]
    S2 --> R
    R --> P["Raster ingestion<br/>Tiling and NoData masks"]
    P --> N["Preprocessing"]
    N --> SAR["SAR backscatter<br/>Water classification"]
    N --> OPT["Optical reflectance<br/>NDWI, MNDWI, NDVI"]
    OPT --> LC["Coastal land cover"]
    SAR --> ML["Water segmentation"]
    OPT --> ML
    SAR --> C["Temporal and cross-sensor<br/>comparison"]
    OPT --> C
    ML --> E["Scientific evaluation"]
    C --> E
    LC --> G["JSON results store"]
    E --> G
    G --> A["REST API"]
    G --> V["Maps and scientific reports"]
```

The processing modules share validated data contracts. Each analysis uses valid observations and spatial metadata; the evaluation stage records agreement metrics and limitations alongside the outputs. The final results are stored as JSON and presented through the API and standalone reports.

More in [docs/PROJECT_SPEC.md](docs/PROJECT_SPEC.md) and [docs/ACCEPTANCE_AUDIT.md](docs/ACCEPTANCE_AUDIT.md). The architecture above shows the implemented baseline rather than the originally proposed server and database stack.

## How it works

1. **Validate and ingest:** Check dataset provenance and SHA-256, then read raster windows with CRS, transforms and NoData masks intact.
2. **Analyze by sensor:** Use SAR backscatter thresholds for water; convert optical bands to reflectance and calculate NDWI, MNDWI and NDVI for water and vegetation analysis.
3. **Evaluate and compare:** Align valid observations before calculating water-area change and cross-sensor agreement. Train the logistic water segmenter on spatially separated March partitions, freeze and reload it, then evaluate on the held-out December scene against Sentinel-2 SCL water pseudo-labels.
4. **Publish results:** Save maps, statistics and HTML/Markdown reports; serve stored results through the local JSON API.

The December scene is held out from training. SCL water labels are derived from a satellite product and are not independently collected ground truth.

## Modules

| | Module | In one sentence |
| --- | --- | --- |
| 1 | [Shared data contracts](shared/) | Validates raster metadata, sensor profiles, provenance and integrity |
| 2 | [Raster processing](sar_core/) | Reads raster windows and normalizes SAR intensity |
| 3 | [Water mapping](environmental_analysis/water.py) | Produces SAR and optical surface-water masks |
| 4 | [Vegetation](environmental_analysis/vegetation.py) | Computes vegetation indices |
| 5 | [Land cover](environmental_analysis/land_cover.py) | Classifies coastal land-cover categories |
| 6 | [Segmentation](models/segmentation.py) | Trains, exports, reloads and evaluates the logistic water segmenter |
| 7 | [Change analysis](environmental_analysis/change.py) | Computes water gain, loss and net change between observations |
| 8 | [Temporal analysis](environmental_analysis/temporal.py) | Supports multi-date environmental comparisons |
| 9 | [Evaluation](evaluation/) | Calculates agreement metrics and measures latency and Python memory |
| 10 | [Visualization](environmental_analysis/visualization.py) | Produces geospatial quicklooks and change maps |
| 11 | [API and reporting](api/) | Stores results, serves JSON and writes HTML and Markdown reports |
| 12 | [Experiment scripts](scripts/) | Runs dataset acquisition, analysis and reproducible verification |

## Results

The real-data case study covers Chilika Lagoon using Sentinel-2 L2A imagery acquired on 2 March and 27 December 2024 and Sentinel-1 RTC imagery acquired on 20 December 2024.

### Water extent and vegetation

The bi-temporal optical comparison uses a 2048 × 2048 grid at 10 m resolution in EPSG:32645.

| Measurement | Result |
| --- | ---: |
| Surface water — 2 March 2024 | 278.2099 km² |
| Surface water — 27 December 2024 | 279.2290 km² |
| Net water extent change | +1.0191 km² |
| Mean NDVI change | -0.0510 |

### Cross-sensor agreement

| Measurement | Result |
| --- | ---: |
| Sentinel-1 RTC water area | 285.3814 km² |
| Sentinel-2 L2A water area | 279.3497 km² |
| IoU | 0.9143 |
| F1 | 0.9552 |
| Cohen's kappa | 0.8627 |

The sensors were acquired seven days apart. Their agreement does not establish absolute classification accuracy.

### Machine learning evaluation

| Evaluation partition / method | Evaluated pixels | IoU | F1 |
| --- | ---: | ---: | ---: |
| March validation — logistic model | 836,670 | 0.9973 | 0.9987 |
| December held-out scene — classical NDWI | 4,190,708 | 0.9887 | 0.9943 |
| December held-out scene — frozen logistic model | 4,190,708 | 0.9839 | 0.9919 |

All three comparisons use Sentinel-2 SCL class 6 as pseudo-labels. The classical NDWI baseline gives higher agreement than the frozen model on the held-out December scene. These results are not independent ground-truth accuracy estimates.

Full experimental evidence: [Acceptance audit](docs/ACCEPTANCE_AUDIT.md) · [ML evaluation metrics](docs/evidence/ml_cross_date_eval.json).

## Setup

The project uses Python 3.12 and was developed on Windows with Command Prompt. Git and Python are required; Docker is optional for local use.

```cmd
git clone https://github.com/sumithreddy11/SagarWatch-SAR.git
cd SagarWatch-SAR
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Linux, create the environment with `python3.12 -m venv .venv` and activate it with `source .venv/bin/activate` before installing dependencies.

Raw satellite data is not included in Git. See [scripts/](scripts/) for the acquisition and analysis programs and [docs/DATASET_VALIDATION.md](docs/DATASET_VALIDATION.md) for dataset verification.

## Run

### Software demonstration

```cmd
python -m scripts.run_pipeline --mode sar-demo --output-dir outputs/pipeline
```

This uses deterministic synthetic coastal SAR arrays. It verifies the processing pipeline without downloading satellite data; it is not a real-data accuracy experiment.

Generated outputs include:

- `outputs/pipeline/sar_t1_water_overview.png`
- `outputs/pipeline/sar_water_change_map.png`
- `outputs/pipeline/sar-software-verification_report.html`
- `outputs/pipeline/results/`

The local optical integration fixture can also be checked with `--mode fixture` when its raster is available. Use `--mode all` to run both modes when the fixture has been acquired.

### API

After running the pipeline, start the server:

```cmd
python -m api.service --host 127.0.0.1 --port 8000
```

| Endpoint | Purpose |
| --- | --- |
| [/health](http://127.0.0.1:8000/health) | Service health |
| [/api/v1/sensors](http://127.0.0.1:8000/api/v1/sensors) | Configured sensor profiles |
| [/api/v1/datasets](http://127.0.0.1:8000/api/v1/datasets) | Dataset registry (empty if not configured) |
| [/api/v1/results](http://127.0.0.1:8000/api/v1/results) | Stored analysis runs |
| [/api/v1/results/sar-software-verification](http://127.0.0.1:8000/api/v1/results/sar-software-verification) | Synthetic demonstration results |

Open the generated HTML report directly in a browser to view the maps and evaluation summary.

### Docker

```bash
docker build -t sagarwatch-sar .
docker run --rm sagarwatch-sar
```

The Docker image runs the synthetic software demonstration by default. GitHub Actions verifies both the container pipeline and the API endpoints.

## Tests

```cmd
python -m pytest tests -q
```

With the local satellite datasets, the expected result is **316 passed**. On a fresh clone it is **306 passed, 10 skipped**, because 10 tests need real imagery that is not stored in Git. GitHub Actions also runs the regression suite, builds the Docker image, executes the synthetic pipeline and checks the containerized API.

See [CI workflow](.github/workflows/ci.yml) and the [verified release-baseline run](https://github.com/sumithreddy11/SagarWatch-SAR/actions/runs/52227379649).

## Project layout

```
shared/                    data contracts, configuration, provenance, integrity
sar_core/                  raster tiling and SAR normalization
environmental_analysis/    water, vegetation, land cover, change and maps
models/                    segmentation and model persistence
evaluation/                agreement metrics and benchmarking
api/                       JSON results store, HTTP service and reports
scripts/                   dataset acquisition and experiment runners
configs/                   sensor profiles and processing settings
data/                      manifests and local dataset workspace
docs/                      specification, development guide, audit and evidence
tests/                     automated unit and integration tests
Dockerfile                 reproducible Linux container
requirements.txt           Python dependencies
requirements-lock.txt      exact versions from the original environment
```

See the [development guide](docs/DEVELOPMENT.md) for project principles and workflow, and [project status](docs/PROJECT_STATUS.md) for open work. Configuration is kept in `configs/`. Raw satellite products and generated outputs are kept outside version control. The [release notes](docs/RELEASE_NOTES.md) describe the accepted research prototype.

## Limits

- SCL-derived pseudo-labels and SAR–optical agreement do not replace independently verified ground truth. A suitable independent reference matched to the 2024 observations is still needed.
- Sentinel-1 experiments use radiometrically terrain-corrected linear gamma0 imagery, not raw Level-1 GRD products.
- The implemented API uses Python's standard library, a JSON result store and standalone HTML reports rather than FastAPI, PostGIS and Leaflet. It is a research prototype, not a production service.
- Run the HTTP API locally; authentication and public deployment are outside the verified baseline.
- Docker execution is verified in GitHub Actions, but was not tested on the local Windows host.
- The project is limited to civilian environmental research.

See the [five-phase acceptance audit](docs/ACCEPTANCE_AUDIT.md) for the complete scope and remaining limitations.
