# syntax=docker/dockerfile:1

FROM node:20.19.1-bookworm-slim AS frontend-build

WORKDIR /app

# npm ci uses the committed lockfile rather than resolving a new dependency tree.
COPY package.json package-lock.json ./
RUN npm ci

COPY frontend ./frontend
COPY postcss.config.js tailwind.config.js vite.config.ts ./
RUN npm run build


FROM python:3.12.8-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app \
    PORT=5001

WORKDIR /app

# The web requirements include packages with native extensions (for example
# bcrypt); remove apt metadata after the install to keep the image lean.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install the resolver-generated web lock so transitive versions do not drift.
COPY requirements_web.lock ./
RUN python -m pip install --no-cache-dir --requirement requirements_web.lock

COPY backend ./backend
COPY config ./config
COPY --from=frontend-build /app/dist ./dist

RUN mkdir --parents uploads analysis_output chromadb_store

EXPOSE 5001

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5001/api/health')"

CMD ["sh", "-c", "exec gunicorn backend.web.forensic_web_app:app --bind 0.0.0.0:${PORT:-5001} --timeout 120"]
