from fastapi import APIRouter

from src.api.files import router as files_router
from src.api.alerts import router as alerts_router

router = APIRouter()
router.include_router(files_router)
router.include_router(alerts_router)
