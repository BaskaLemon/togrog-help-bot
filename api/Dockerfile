FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Dependencies first so code changes don't reinstall them.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
COPY content ./content
RUN uv sync --frozen --no-dev

ENV CONTENT_DIR=/app/content
EXPOSE 8000
USER nobody
CMD ["uv", "run", "--no-sync", "uvicorn", "helpbot.main:app", "--host", "0.0.0.0", "--port", "8000"]
