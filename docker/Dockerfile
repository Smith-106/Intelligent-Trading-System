# Stage 1: Build Station React/Vite frontend bundle (W2-PR4).
FROM node:22-bookworm-slim@sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e AS frontend-builder

WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

# Stage 2: Pinned to an immutable Docker Hub manifest-list digest (W1-PR5 supply-chain hardening).
FROM python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl && rm -rf /var/lib/apt/lists/*

# Package metadata, source, and built Station frontend bundle
COPY pyproject.toml README.md ./
COPY quantflow ./quantflow
COPY --from=frontend-builder /build/quantflow/web/static/dist ./quantflow/web/static/dist

# Runtime deps
RUN pip install --no-cache-dir .

# Runtime assets (scripts/ is excluded — production code has zero scripts.* imports)
COPY docker ./docker

# ISS-005 (SEC-012): run as a non-root user so a container escape / RCE inside
# the process does not immediately have root privileges over the filesystem.
RUN groupadd --system --gid 1001 quantflow \
    && useradd --system --uid 1001 --gid quantflow --no-create-home --home-dir /app quantflow \
    && chown -R quantflow:quantflow /app
USER quantflow

EXPOSE 8000

CMD ["quantflow", "run", "--mode", "paper", "--interval", "60"]
