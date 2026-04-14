# Main file, starting place

from fastapi import FastAPI
# Initiate FAST API and create the object "app"
from src.api.pages import router as pages_router
from src.services.logging_config import get_logger
import uvicorn

logger = get_logger(__name__)

app = FastAPI(title="Tracker API")

# A router packs routes into a prefix, "/pages", into another file
# Example, call localhost:8000/pages/..., which is defined in that file

app.include_router(pages_router)

@app.get("/")
def root():
    logger.info("GET / called")
    return {"message": "Hello world"}

@app.get("/home")
def home():
    logger.info("GET /home called")
    return {"message": "Home page. Welcome Janushan"}

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
