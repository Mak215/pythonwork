from mlspin_scraper import MLSPinScraper
from database import Database
import azure.servicebus as servicebus
import json


async def process_scrape_job(job_id: str, properties: list):
    db = Database()
    try:
        # Update job status
        await db.update_job_progress(job_id, 0, "PROCESSING")

        scraper = MLSPinScraper()
        if not scraper.login():
            raise Exception("Failed to login to MLS")

        results = []
        processed = 0

        for property_data in properties:
            data = scraper.get_address_data(property_data)
            if data:
                # Store results in batches for better performance
                if len(data) >= 100:
                    await db.store_scrape_results(job_id, data)
                    results = []
                else:
                    results.extend(data)

            processed += 1
            await db.update_job_progress(job_id, processed)

        # Store any remaining results
        if results:
            await db.store_scrape_results(job_id, results)

        # Update job status to completed
        await db.update_job_progress(job_id, processed, "COMPLETED")

    except Exception as e:
        await db.update_job_progress(job_id, processed, "FAILED")
        # Log error details
        await db.store_error(job_id, str(e))
    finally:
        scraper.logout_and_close()
