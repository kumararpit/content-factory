# Content Factory - Phase 1

A distributed, asynchronous content processing system using FastAPI, Redis, PostgreSQL, and a background worker.

## Architecture

- **api/**: FastAPI application for job submission.
- **worker/**: Background processor for job generation.
- **shared/**: Shared SQLAlchemy models and database configuration.
- **compose.yaml**: Docker/Podman orchestration for all services.
- **alembic/**: Database migrations.

## Getting Started (Podman/Docker)

To start the system on Fedora/Linux with Podman:

1.  **Enable the Podman user socket** (if not already running):
    ```bash
    systemctl --user enable --now podman.socket
    ```

2.  **Set the DOCKER_HOST and start services**:
    ```bash
    export DOCKER_HOST=unix:///run/user/$(id -u)/podman/podman.sock
    docker compose up -d --build
    ```

## Testing the System

### 1. Health Check
Verify the API is running:
```bash
curl http://localhost:8000/health
```

### 2.  **Monitor Startup**:
    ```bash
    watch docker ps
    ```
    *(Wait until all containers show as "Up" or "Running")*

### 3. Submit a Job
Create a new content generation job:
```bash
curl -X POST http://localhost:8000/api/v1/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Sustainable Gardening",
    "payload": {
      "target_audience": "Beginners",
      "format": "vlog_script"
    }
  }'
```

### 3. Monitor the Worker
Check the worker logs to see the job being picked up and processed:
```bash
docker logs -f content-worker
```

### 4. Direct Database Check (via API container)
Check if the job was saved to the database:
```bash
docker exec -it content-api alembic history
```

## Troubleshooting

- **Socket Error**: If you see `connect: no such file or directory`, ensure the `podman.socket` is enabled and the `DOCKER_HOST` variable is exported (see Step 1 & 2 above).
- **Fallback**: If `docker compose` is missing, you can use `podman-compose up -d --build`.
