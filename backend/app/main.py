from fastapi import FastAPI
from backend.app.routes import alerts
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Defect Radar")
app.include_router(alerts.router, prefix="/api")

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")