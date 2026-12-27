
# SagarWatch-SAR

A research prototype for satellite-based maritime domain
awareness using Synthetic Aperture Radar (SAR) imagery
and historical Automatic Identification System (AIS) data.

## Project Objectives

- Multi-sensor SAR imagery ingestion.
- Classical ship detection using CA-CFAR.
- Deep learning-based ship detection.
- Geospatial detection localization.
- Historical AIS correlation.
- Cross-sensor performance evaluation.
- Interactive maritime visualization.

## Target Satellite Sensors

- Sentinel-1
- EOS-04 (RISAT-1A)
- NISAR

## Development Environment

- Windows
- Python 3.12
- VS Code
- Git
- Google Colab for GPU-based model training

## Local Setup

Create a virtual environment:

    py -3.12 -m venv .venv

Activate the environment:

    .venv\Scripts\activate.bat

Install dependencies:

    python -m pip install -r requirements-lock.txt

## Development Status

Phase 1: Data acquisition and repository scaffolding.

The project is currently under active development.
Detection algorithms and evaluation results are not yet available.

## Scope

SagarWatch-SAR is a research prototype and does not
provide live operational maritime surveillance.
