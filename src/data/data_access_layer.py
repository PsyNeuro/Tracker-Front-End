# Database repository for items/ db handler

import os
import requests
from google.cloud import firestore
from google.oauth2 import service_account
from google.auth.transport.requests import Request
from datetime import datetime
from datetime import timedelta
from time import (
    perf_counter,
)  # This counts the time that something is running for in milliseconds, telling you how long a failure is
from ..services.logging_config import get_logger

logger = get_logger(__name__)


class DAL:
    def __init__(self, project_id="ai-app-tracking", timeout=30):
        self.project_id = project_id
        self.timeout = timeout  # Timeout is the time limit, 30s time limit
        self._auth_request = Request()
        logger.info(
            "Initializing DAL with project_id=%s timeout=%ss",
            self.project_id,
            self.timeout,
        )

        try:
            firebase_key_path = os.environ["FIREBASE_KEY"]
            logger.info("Loading Firebase credentials from FIREBASE_KEY path")

            self.credentials = service_account.Credentials.from_service_account_file(
                firebase_key_path,
                scopes=["https://www.googleapis.com/auth/datastore"],
            )
            self.credentials.refresh(self._auth_request)
            self.db = firestore.Client(
                project=self.project_id,
                credentials=self.credentials,
            )
            logger.info("Firebase access token refreshed successfully")
        except Exception as exc:
            logger.exception("Failed to initialize Firestore client: %s", exc)
            raise

    def _get_auth_header(self):
        if not self.credentials.valid:
            logger.info("Refreshing Firebase credentials token")
            self.credentials.refresh(self._auth_request)
        return {"Authorization": f"Bearer {self.credentials.token}"}

    def _build_document_url(self, date):

        url_dat = f"https://firestore.googleapis.com/v1/projects/{self.project_id}/databases/(default)/documents/filtered_data/{date}/snapshots"
        url_summ = f"https://firestore.googleapis.com/v1/projects/{self.project_id}/databases/(default)/documents/summaries/{date}/snapshots"

        return (url_dat, url_summ)

    def get_document(self, date):
        started_at = perf_counter()
        logger.info("Starting Firestore snapshot fetch for date=%s", date)
        url_dat, url_summ = self._build_document_url(date)
        logger.info("Request URL (data): %s", url_dat)
        logger.info("Request URL (summary): %s", url_summ)

        try:
            response_dat = requests.get(
                url_dat,
                headers=self._get_auth_header(),
                timeout=self.timeout,
            )

            response_summ = requests.get(
                url_summ,
                headers=self._get_auth_header(),
                timeout=self.timeout,
            )

            response_dat.raise_for_status()
            response_summ.raise_for_status()

            elapsed_ms = (perf_counter() - started_at) * 1000
            logger.info(
                "Firestore snapshot fetch succeeded for date=%s status_data=%s status_summary=%s duration_ms=%.2f",
                date,
                response_dat.status_code,
                response_summ.status_code,
                elapsed_ms,
            )

            return response_dat.json(), response_summ.json()
        except requests.RequestException:
            elapsed_ms = (perf_counter() - started_at) * 1000
            logger.exception(
                "Firestore snapshot fetch failed for date=%s after %.2fms",
                date,
                elapsed_ms,
            )
            raise

    def data_summary_call(self, date: str | None = None):

        if date is None:
            yesterday_str = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            logger.info("No date provided; using default date=%s", yesterday_str)
            return self.get_document(yesterday_str)
        else:
            logger.info("Using provided date=%s", date)
            return self.get_document(date)
