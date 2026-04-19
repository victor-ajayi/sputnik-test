import logging
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import get_settings
from src.models import Alert, StoredFile
from src.repositories import FileRepository, AlertRepository
from src.utils import safe_path_join

logger = logging.getLogger(__name__)
settings = get_settings()


class ScanResult:
    def __init__(self):
        self.reasons: list[str] = []

    @property
    def is_suspicious(self) -> bool:
        return len(self.reasons) > 0


def scan_file_for_threats(file_item: StoredFile) -> tuple[str, str | None, bool]:
    result = ScanResult()
    extension = Path(file_item.original_name).suffix.lower()

    if extension in settings.SUSPICIOUS_EXTENSIONS:
        result.reasons.append(f"suspicious extension {extension}")

    if file_item.size > settings.SIZE_THRESHOLD_BYTES:
        result.reasons.append(
            f"file is larger than {settings.SIZE_THRESHOLD_BYTES / (1024 * 1024):.0f} MB"
        )

    if extension == ".pdf" and file_item.mime_type not in {
        "application/pdf",
        "application/octet-stream",
    }:
        result.reasons.append("pdf extension does not match mime type")

    if result.is_suspicious:
        return "suspicious", ", ".join(result.reasons), True
    return "clean", "no threats found", False


def extract_metadata(file_item: StoredFile, stored_path: Path) -> dict:
    metadata = {
        "extension": Path(file_item.original_name).suffix.lower(),
        "size_bytes": file_item.size,
        "mime_type": file_item.mime_type,
    }

    if file_item.mime_type.startswith("text/"):
        content = stored_path.read_text(encoding="utf-8", errors="ignore")
        metadata["line_count"] = len(content.splitlines())
        metadata["char_count"] = len(content)
    elif file_item.mime_type == "application/pdf":
        content = stored_path.read_bytes()
        metadata["approx_page_count"] = max(content.count(b"/Type /Page"), 1)

    return metadata


def generate_alert_level(file_item: StoredFile) -> tuple[str, str]:
    if file_item.processing_status == "failed":
        return "critical", "File processing failed"
    elif file_item.requires_attention:
        return "warning", f"File requires attention: {file_item.scan_details}"
    return "info", "File processed successfully"


async def process_file_sequential(session: AsyncSession, file_id: str) -> None:
    file_repo = FileRepository(session)
    alert_repo = AlertRepository(session)

    file_item = await file_repo.get_by_id(file_id)
    if not file_item:
        logger.warning(f"File {file_id} not found during processing")
        return

    file_item.processing_status = "processing"
    await file_repo.update(file_item)
    logger.info(f"Starting threat scan for file: {file_id}")

    scan_status, scan_details, requires_attention = scan_file_for_threats(file_item)
    file_item.scan_status = scan_status
    file_item.scan_details = scan_details
    file_item.requires_attention = requires_attention
    await file_repo.update(file_item)
    logger.info(f"Threat scan completed for {file_id}: {scan_status}")

    stored_path = safe_path_join(settings.STORAGE_DIR, file_item.stored_name)
    if not stored_path.exists():
        file_item.processing_status = "failed"
        await file_repo.update(file_item)
        logger.error(f"Stored file not found for {file_id}")
    else:
        metadata = extract_metadata(file_item, stored_path)
        file_item.metadata_json = metadata
        file_item.processing_status = "processed"
        await file_repo.update(file_item)
        logger.info(f"Metadata extracted for {file_id}")

    alert_level, alert_message = generate_alert_level(file_item)
    alert = Alert(file_id=file_id, level=alert_level, message=alert_message)
    await alert_repo.add(alert)
    logger.info(f"Alert created for {file_id}: {alert_level}")
