import json
import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db, engine
from shared.models import Base, Job, JobStatus
import redis.asyncio as redis

app = FastAPI(title="Content Factory API")

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

@app.on_event("startup")
async def startup():
    # Migrations are handled by Alembic in the entrypoint command
    pass

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/v1/jobs")
async def create_job(payload: dict, topic: str = None, db: AsyncSession = Depends(get_db)):
    # Save to DB
    new_job = Job(topic=topic, status=JobStatus.QUEUED_FOR_GENERATION)
    db.add(new_job)
    await db.commit()
    await db.refresh(new_job)
    
    # Push to Redis queue
    job_data = {
        "job_id": str(new_job.id),  # UUID to string for JSON serialization
        "payload": payload
    }
    await redis_client.lpush("jobs_queue", json.dumps(job_data))
    
    return {"job_id": str(new_job.id), "status": new_job.status}
