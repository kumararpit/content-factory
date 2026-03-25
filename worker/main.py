import asyncio
import json
import os
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import AsyncSessionLocal
from shared.models import Job, JobStatus, ContentVersion

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

async def process_job(job_data):
    job_id = job_data.get("job_id")
    payload = job_data.get("payload")
    print(f"[*] Processing job {job_id}...")
    
    async with AsyncSessionLocal() as db:
        job = await db.get(Job, job_id)
        if job:
            job.status = JobStatus.GENERATING
            await db.commit()
            
            # Simulate processing (e.g. LLM generation)
            await asyncio.sleep(2)
            
            # Create content version
            cv = ContentVersion(
                job_id=job.id,
                version_number=1,
                script_payload=payload
            )
            db.add(cv)
            job.status = JobStatus.PENDING_REVIEW
            await db.commit()
    
    print(f"[x] Job {job_id} completed (PENDING_REVIEW).")

async def main():
    print("Worker starting... Waiting for jobs.")
    redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    
    while True:
        try:
            # Blocking POP from the queue
            result = await redis_client.brpop("jobs_queue", timeout=5)
            if result:
                queue_name, data = result
                job_data = json.loads(data)
                await process_job(job_data)
        except Exception as e:
            print(f"Error in worker: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())
