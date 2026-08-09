# Claude Forge backend — FastAPI + Claude Agent SDK.
# The Agent SDK drives the Claude Code CLI as a subprocess, so the image
# needs Node.js alongside Python.
FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates git \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && npm install -g @anthropic-ai/claude-code \
    && npm cache clean --force \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md ./
COPY backend ./backend
RUN pip install --no-cache-dir .

# Non-root user with a writable HOME — the Claude CLI persists session
# transcripts under ~/.claude.
RUN useradd -m -u 10001 forge \
    && mkdir -p /app/generated_decks /app/uploads \
    && chown -R forge:forge /app
USER forge
ENV HOME=/home/forge

EXPOSE 8080
CMD uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8080}
