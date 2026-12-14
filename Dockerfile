FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

FROM base AS dev

COPY pyproject.toml README.md ./
COPY src ./src
COPY extension ./extension
RUN pip install -e ".[dev]"
COPY alembic.ini ./
COPY tests ./tests
COPY scripts ./scripts

CMD ["sh", "scripts/check.sh"]

FROM base AS runtime

COPY pyproject.toml README.md ./
COPY src ./src
COPY extension ./extension
RUN pip install .

ENV TAILORED_SOURCE_DIR=/app

RUN useradd --create-home --uid 1001 tailored && mkdir /data && chown tailored /data
USER tailored

EXPOSE 8000

CMD ["sh", "-c", "python -m tailored.migrate && exec uvicorn tailored.main:app --host 0.0.0.0 --port 8000"]
