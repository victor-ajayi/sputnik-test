import asyncio
import logging
from typing import Any

from src.celery import celery_app
from src.database import AsyncSessionLocal
from src.services.scan_service import process_file_sequential

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_file_async(self, file_id: str) -> dict[str, Any]:
    try:

        async def _process():
            async with AsyncSessionLocal() as session:
                await process_file_sequential(session, file_id)

        asyncio.run(_process())
        logger.info(f"Successfully processed file: {file_id}")
        return {"status": "success", "file_id": file_id}

    except Exception as exc:
        logger.error(f"Error processing file {file_id}: {exc}", exc_info=True)
        raise self.retry(exc=exc)


@celery_app.task(bind=True)
def health_check(self) -> dict[str, str]:
    return {"status": "healthy", "worker": self.request.hostname}
