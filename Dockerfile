FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && python -c "import rasterio, numpy, scipy, skimage, pydantic, yaml, matplotlib; print('geospatial_imports_ok')"

COPY configs/ configs/
COPY shared/ shared/
COPY sar_core/ sar_core/
COPY environmental_analysis/ environmental_analysis/
COPY evaluation/ evaluation/
COPY models/ models/
COPY api/ api/
COPY scripts/ scripts/

EXPOSE 8000

CMD ["python", "-m", "scripts.run_pipeline", "--mode", "sar-demo", "--output-dir", "/app/outputs/pipeline"]
