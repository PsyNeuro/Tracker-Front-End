# Here we define the functions that will be used in these routes
from fastapi import APIRouter, HTTPException
from time import perf_counter

from src.services.analytics_functions import get_item_by_date
from src.data.data_access_layer import DAL
from src.services.logging_config import get_logger


# Here we use a router to group the analaytics/db related api calls in one file
# We will use another for pages
router = APIRouter(prefix="/pages", tags=["pages"])
logger = get_logger(__name__)

db = DAL()


@router.get("")  # two decorators allows you to call /pages OR /pages/"date"
@router.get("/{date}")
async def get_item(date: str | None = None):
    """Get item by date"""
    started_at = perf_counter()
    if date is None:
        logger.info("GET /pages called (no date provided)")
    else:
        logger.info("GET /pages/%s called", date)

    try:
        extracted_data, summary_data = await get_item_by_date(date)

        if not extracted_data and not summary_data:
            elapsed_ms = (perf_counter() - started_at) * 1000
            logger.warning(
                "No analytics data found for date=%s duration_ms=%.2f", date, elapsed_ms
            )
            raise HTTPException(status_code=404, detail="Item not found")

        elapsed_ms = (perf_counter() - started_at) * 1000
        logger.info(
            "GET /pages/%s succeeded data_keys=%s duration_ms=%.2f",
            date if date is not None else "(default)",
            list(extracted_data.keys()),
            elapsed_ms,
        )
        return extracted_data, summary_data
    except HTTPException:
        raise
    except Exception:
        elapsed_ms = (perf_counter() - started_at) * 1000
        logger.exception(
            "GET /pages failed for date=%s duration_ms=%.2f", date, elapsed_ms
        )
        raise HTTPException(status_code=500, detail="Internal server error")
