# Here are the functions that are run from those routes
# E.g. route.get("/") --> calls get all items from here
# Here functions are called from a sort of db handler in data

from ..data.data_access_layer import (
    query_item_by_id,

)

async def get_item_by_id(item_id: int):
    """Fetch item by ID from DB"""
    item = await query_item_by_id(item_id)
    return item
