# Here we define the functions that will be used in these routes
from fastapi import APIRouter
# from ..services.analytics_functions

# Here we use a router to group the analaytics/db related api calls in one file
# We will use another for pages
router = APIRouter(prefix="/analytics", tags=["analytics"])

# Define those routes

# @router.get("/{item_id}")
# async def get_item(item_id: int):
#     """Get item by ID"""
#     item = await get_item_by_id(item_id)
#     if not item:
#         raise HTTPException(status_code=404, detail="Item not found")
#     return item


