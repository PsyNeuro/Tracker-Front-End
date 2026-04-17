# Here are the functions that are run from those routes
# E.g. route.get("/") --> calls get all items from here
# Here functions are called from a sort of db handler in data

from time import perf_counter
from typing import Any

from ..data.data_access_layer import DAL
from ..services.logging_config import get_logger

logger = get_logger(__name__)

db = DAL()


def extract_data_and_summary(
    data_json: dict[str, Any], summary_json: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, str]]:
    """Extract primary analytics data and separate summary fields from Firestore JSON."""
    data_docs = data_json.get("documents", [])
    summary_docs = summary_json.get("documents", [])

    data_fields = data_docs[0].get("fields", {}) if data_docs else {}
    extracted_data = (
        data_fields.get("filt_result", {}).get("mapValue", {}).get("fields", {})
    )

    summary_fields = summary_docs[0].get("fields", {}) if summary_docs else {}
    summary_data = {
        "memory_process": summary_fields.get("memory_process", {}).get(
            "stringValue", ""
        ),
        "cpu_process": summary_fields.get("cpu_process", {}).get("stringValue", ""),
        "processes": summary_fields.get("processes", {}).get("stringValue", ""),
    }

    return extracted_data, summary_data


async def get_item_by_date(date: str | None = None):
    """Fetch item by ID from DB"""
    started_at = perf_counter()
    logger.info("analytics.get_item_by_date started for date=%s", date)

    try:
        dat, summ = db.data_summary_call(date)
        extracted_data, summary_data = extract_data_and_summary(dat, summ)
        elapsed_ms = (perf_counter() - started_at) * 1000
        logger.info(
            "analytics.get_item_by_date succeeded for date=%s duration_ms=%.2f",
            date,
            elapsed_ms,
        )
        return extracted_data, summary_data
    except Exception:
        elapsed_ms = (perf_counter() - started_at) * 1000
        logger.exception(
            "analytics.get_item_by_date failed for date=%s duration_ms=%.2f",
            date,
            elapsed_ms,
        )
        raise
