from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import azure.servicebus as servicebus
from datetime import datetime
import uuid
from database import JobStatus, create_job, get_job_status
from azure.storage.blob import BlobServiceClient
from database import Database
from config import Config
import json

app = FastAPI()


class PropertyRequest(BaseModel):
    first_name: str
    last_name: str
    address: str
    city: str
    # ... other fields


class ScrapeRequest(BaseModel):
    properties: List[PropertyRequest]


@app.post("/api/scrape")
async def initiate_scrape(request: ScrapeRequest):
    # Generate unique job ID
    job_id = str(uuid.uuid4())

    try:
        # Create job record in database
        await create_job(
            job_id=job_id,
            status="PENDING",
            total_records=len(request.properties),
            created_at=datetime.utcnow(),
        )

        # Send message to Azure Service Bus
        await send_to_queue(job_id, request.properties)

        return {
            "status": "success",
            "message": "Scraping job initiated",
            "job_id": job_id,
            "status_endpoint": f"/api/jobs/{job_id}",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    job = await get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    response = {
        "job_id": job_id,
        "status": job.status,
        "progress": {"total": job.total_records, "processed": job.processed_records},
        "created_at": job.created_at,
    }

    if job.status == "COMPLETED":
        response["result_url"] = generate_download_url(job_id)

    return response


@app.get("/api/jobs/{job_id}/results")
async def get_job_results(job_id: str):
    db = Database()
    job = await db.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job["status"] != "COMPLETED":
        return {
            "status": job["status"],
            "progress": {
                "total": job["total_records"],
                "processed": job["processed_records"],
            },
        }

    # Fetch results from Cosmos DB
    results = await db.get_job_results(job_id)
    return {"status": "COMPLETED", "results": [item["data"] for item in results]}


async def send_to_queue(job_id: str, properties: List[PropertyRequest]):
    async with servicebus.ServiceBusClient.from_connection_string(
        Config.SERVICE_BUS_CONNECTION_STRING
    ) as client:
        async with client.get_queue_sender(
            queue_name=Config.SERVICE_BUS_QUEUE_NAME
        ) as sender:
            message = servicebus.ServiceBusMessage(
                json.dumps({"job_id": job_id, "properties": properties})
            )
            await sender.send_messages(message)
