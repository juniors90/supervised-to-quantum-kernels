# syntax=docker/dockerfile:1
FROM python:3.12-slim

# Match the host user so files created in bind mounts keep your ownership (Linux).
ARG HOST_UID=1000
ARG HOST_GID=1000

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN groupadd --gid ${HOST_GID} app \
 && useradd --create-home --uid ${HOST_UID} --gid ${HOST_GID} --shell /bin/bash app

WORKDIR /workspace

# Install dependencies first so this layer is cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the project (docker-compose bind-mounts these folders over it for live editing).
COPY --chown=app:app notebooks/ notebooks/
COPY --chown=app:app scripts/   scripts/
RUN chmod +x scripts/*.sh && chown -R app:app /workspace

USER app
EXPOSE 8888

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8888/api')" || exit 1

# The access token comes from the JUPYTER_TOKEN environment variable (see docker-compose.yml).
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--ServerApp.root_dir=/workspace"]
