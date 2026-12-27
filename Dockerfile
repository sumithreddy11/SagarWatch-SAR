FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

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
