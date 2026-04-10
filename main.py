# Main file, starting place 

from fastapi import FastAPI
# Initiate FAST API and create the object "app"
from src.api.analytics import router as analytics_router

app = FastAPI(title="Tracker API")

# A router packs routes into a prefix, "/analytics", into another file
# Example, call localhost:8000/analytics/..., which is defined in that file

app.include_router(analytics_router)

@app.get("/")
def root():
    return {"message": "Hello world"}

@app.get("/home")
def home():
    return {"message": "Home page. Welcome Janushan"}

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)