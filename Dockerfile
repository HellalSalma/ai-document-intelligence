
# Stage 1: Build application dependencies
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.9.18 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync \
    --locked \
    --no-dev \
    --no-install-project

# Preload tokenizer data during the build.
ENV TIKTOKEN_CACHE_DIR=/opt/tiktoken-cache

RUN mkdir -p /opt/tiktoken-cache && \
    /app/.venv/bin/python -c \
    "import tiktoken; tiktoken.get_encoding('o200k_base')"


# Stage 2: Runtime environment
FROM python:3.12-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    TIKTOKEN_CACHE_DIR=/opt/tiktoken-cache

WORKDIR /app

RUN groupadd --system appuser && \
    useradd --system \
    --gid appuser \
    --no-create-home \
    appuser

COPY --from=builder /app/.venv /app/.venv

COPY --from=builder /opt/tiktoken-cache /opt/tiktoken-cache

COPY app/ ./app/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s \
    --timeout=5s \
    --start-period=10s \
    --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).close()"]

CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1"]
