# Database repository for items/ db handler

import os
import requests
from google.cloud import firestore
from google.oauth2 import service_account
from google.auth.transport.requests import Request
from datetime import datetime
from datetime import timedelta

class DAL:
    def __init__(self, project_id="ai-app-tracking", timeout=30):
        self.project_id = project_id
        self.timeout = timeout
        self._auth_request = Request()
        
        try:
            firebase_key_path = os.environ["FIREBASE_KEY"]
            #logger.info("Loading Firebase credentials from FIREBASE_KEY path")

            self.credentials = service_account.Credentials.from_service_account_file(
                firebase_key_path,
                scopes=["https://www.googleapis.com/auth/datastore"],
            )
            self.credentials.refresh(self._auth_request)
            self.db = firestore.Client(
                project=self.project_id,
                credentials=self.credentials,
            )
            #logger.info("Firebase access token refreshed successfully")
        except Exception as exc:
            #logger.exception("Failed to initialize Firestore client: %s", exc)
            raise
    
    def _get_auth_header(self):
        if not self.credentials.valid:
            self.credentials.refresh(self._auth_request)
        return {"Authorization": f"Bearer {self.credentials.token}"}

    def _build_document_url(self, date):
        return (
            f"https://firestore.googleapis.com/v1/projects/{self.project_id}"
            f"/databases/(default)/documents/days/{date}/snapshots"
        )

    def get_document(self, date):
        #logger.info("Starting Firestore GET request for %s", date)
        url = self._build_document_url(date)
        #logger.info("Request URL: %s", url)

        try:
            response = requests.get(
                url,
                headers=self._get_auth_header(),
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            #logger.exception("Firestore GET request failed")
            raise

    def running_proc_call(self, date: str | None = None):

        if date is None:
            yesterday_str = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            return self.get_document(yesterday_str)
        else:
            return self.get_document(date)

    # def _log_snapshot_write_ack(self, acknowledge: dict[str, Any]) -> None:
    #     logger.info(
    #         "Snapshot write acknowledged. doc=%s updateTime=%s verified=%s",
    #         acknowledge.get("name"),
    #         acknowledge.get("updateTime"),
    #         acknowledge.get("verified"),
    #     )

        #logger.info("DBHandler initialized")




















# mock_items = [
#     {"id": 1, "name": "Item 1", "description": "First item"},
#     {"id": 2, "name": "Item 2", "description": "Second item"}
# ]

# async def query_all_items():
#     """Get all items from DB"""
#     # TODO: Replace with real DB query
#     # Example: result = await db.fetch("SELECT * FROM items")
#     return mock_items

# async def query_item_by_id(item_id: int):
#     """Get item by ID from DB"""
#     # TODO: Replace with real DB query
#     # Example: result = await db.fetchrow("SELECT * FROM items WHERE id = $1", item_id)
#     return next((item for item in mock_items if item["id"] == item_id), None)

# async def insert_item(name: str, description: str):
#     """Insert new item into DB"""
#     # TODO: Replace with real DB query
#     # Example: result = await db.execute(
#     #     "INSERT INTO items (name, description) VALUES ($1, $2) RETURNING *",
#     #     name, description
#     # )
#     new_item = {
#         "id": len(mock_items) + 1,
#         "name": name,
#         "description": description
#     }
#     mock_items.append(new_item)
#     return new_item
