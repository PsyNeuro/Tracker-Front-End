# Main file, starting place

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

# Initiate FAST API and create the object "app"
from src.api.pages import router as pages_router
from src.services.logging_config import get_logger
import uvicorn


logger = get_logger(__name__)

app = FastAPI(title="Tracker API")


# A router packs routes into a prefix, "/pages", into another file
# Example, call localhost:8000/pages/..., which is defined in that file
app.include_router(pages_router)


# @app.get("/", response_class=FileResponse)
# def root():
#     logger.info("GET / called")

#     home_page = Path("templates/home.html")
#     if home_page.exists():
#         logger.info("Serving static home.html from %s", home_page)
#         return FileResponse(home_page)

#     logger.error("Static home.html not found at %s", home_page)
#     raise HTTPException(status_code=404, detail="Static home page not found")


@app.get("/home")
def home():
    logger.info("GET /home called")
    return {"message": "Home page. Welcome Janushan"}


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
