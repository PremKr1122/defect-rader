from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.app.routes import alerts, corrections, upload

app = FastAPI(title="Defect Radar")
for module in (alerts, corrections, upload):
    app.include_router(module.router, prefix="/api")

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
