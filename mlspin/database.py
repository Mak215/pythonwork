from azure.cosmos import CosmosClient, PartitionKey
from datetime import datetime
from typing import Optional, Dict, Any


class Database:
    def __init__(self):
        self.client = CosmosClient.from_connection_string(
            settings.COSMOS_CONNECTION_STRING
        )
        self.database = self.client.get_database_client(settings.COSMOS_DATABASE_NAME)
        self.jobs_container = self.database.get_container_client("jobs")
        self.results_container = self.database.get_container_client("scrape_results")

    async def create_job(
        self, job_id: str, status: str, total_records: int, created_at: datetime
    ):
        job_item = {
            "id": job_id,
            "status": status,
            "total_records": total_records,
            "processed_records": 0,
            "created_at": created_at.isoformat(),
            "type": "job",  # Used for partitioning
        }
        await self.jobs_container.create_item(job_item)

    async def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        query = f"SELECT * FROM c WHERE c.id = '{job_id}' AND c.type = 'job'"
        results = list(
            self.jobs_container.query_items(
                query=query, enable_cross_partition_query=True
            )
        )
        return results[0] if results else None

    async def update_job_progress(
        self, job_id: str, processed_records: int, status: Optional[str] = None
    ):
        job = await self.get_job_status(job_id)
        if job:
            job["processed_records"] = processed_records
            if status:
                job["status"] = status
            await self.jobs_container.replace_item(job["id"], job)

    async def store_scrape_results(self, job_id: str, results: list):
        # Store each result as a separate document
        for result in results:
            result_item = {
                "id": str(uuid.uuid4()),
                "job_id": job_id,
                "type": "result",
                "data": result,
                "created_at": datetime.utcnow().isoformat(),
            }
            await self.results_container.create_item(result_item)

    async def get_job_results(self, job_id: str) -> list:
        query = f"SELECT * FROM c WHERE c.job_id = '{job_id}' AND c.type = 'result'"
        return list(
            self.results_container.query_items(
                query=query, enable_cross_partition_query=True
            )
        )
