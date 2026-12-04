# syntax=docker/dockerfile:1

# Build stage: install the locked dependencies and the package into a virtualenv.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app

# Dependencies first, so this layer is reused until pyproject.toml or uv.lock changes.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

COPY README.md LICENSE ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable

# Runtime stage: only the virtualenv, no uv, no build tools, no source tree.
FROM python:3.12-slim-bookworm AS runtime
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=builder --chown=app:app /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DATA_EXPLORER_UI_HOST=0.0.0.0 \
    DATA_EXPLORER_BACKEND_HOST=0.0.0.0 \
    DATA_EXPLORER_AI_HOST=0.0.0.0 \
    DATA_EXPLORER_DATABASE_HOST=0.0.0.0

USER 10001:10001

# One image runs all four apps. The default is the database, which serves the MCP
# endpoint at /mcp. Override the command to run another app, for example
# `python -m data_explorer_agents.ai.app`. The ports are 8000 (ui), 8001 (backend),
# 8002 (ai), and 8003 (database). Every app answers GET /health, which the
# Kubernetes probes use.
EXPOSE 8003

# Exec form, so python is PID 1 and receives SIGTERM directly. uvicorn shuts down
# gracefully on SIGTERM.
CMD ["python", "-m", "data_explorer_agents.database.app"]
