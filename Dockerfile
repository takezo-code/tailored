FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        tesseract-ocr-por \
        tesseract-ocr-eng \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz-subset0 \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

FROM base AS dev

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install -e ".[dev]"
COPY alembic.ini ./
COPY migrations ./migrations
COPY tests ./tests
COPY scripts ./scripts

CMD ["sh", "scripts/check.sh"]

FROM base AS runtime

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install .
COPY alembic.ini ./
COPY migrations ./migrations

RUN useradd --create-home --uid 1001 tailored \
    && mkdir -p /app/data \
    && chown -R tailored:tailored /app/data
USER tailored

ENV TAILORED_STORAGE_DIR=/app/data

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && exec uvicorn tailored.main:app --host 0.0.0.0 --port 8000"]
