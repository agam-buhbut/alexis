FROM python:3.12-slim

# ffmpeg is needed by the ingest worker (slice 2). The API and worker share one
# image so the transcode ladder and the manifest writer stay in the same tree.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml ./
COPY alexis ./alexis
RUN pip install --no-cache-dir .

CMD ["uvicorn", "alexis.main:app", "--host", "0.0.0.0", "--port", "8000"]
