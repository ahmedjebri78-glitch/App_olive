# Senya API — container for online hosting (e.g. Hugging Face Spaces, Docker SDK, free CPU with 16 GB RAM).
# Secrets (LLM_API_KEY, OPENWEATHER_API_KEY, TAPRA_API_KEY, JWT secret, DATABASE_URL) are set in the host's
# "Secrets / Environment variables" page — never baked into the image.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 YOLO_OFFLINE=1 \
    INFERENCE_MODE=cloud_pytorch MODEL_WEIGHTS_PATH=/app/models/zitouna_yolo11n_detect.pt

RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch torchvision \
 && pip install --no-cache-dir ultralytics psycopg2-binary

COPY app ./app
COPY models ./models

# Hugging Face Spaces expects port 7860
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
