FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.12.4 /uv /bin/uv
ENV UV_PYTHON_DOWNLOADS=never
WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --group dev --no-install-project

COPY src ./src
COPY tests ./tests
RUN uv sync --locked --group dev --no-editable

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
