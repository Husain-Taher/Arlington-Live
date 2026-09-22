import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import routes, signals, traffic, places, assistant, ws, sources, imagery, buildings
from app.services.ingestion.scheduler import ingestion_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("arlington_live")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start continuous ingestion loop on startup
    ingestion_scheduler.start()
    yield
    # Stop background tasks on shutdown
    ingestion_scheduler.stop()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Arlington Live Intelligent Navigation Platform & Digital Twin API (Master Live Data Architecture)",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount endpoints
app.include_router(routes.router, prefix=settings.API_V1_STR, tags=["routing"])
app.include_router(signals.router, prefix=settings.API_V1_STR, tags=["signals"])
app.include_router(traffic.router, prefix=settings.API_V1_STR, tags=["traffic"])
app.include_router(places.router, prefix=settings.API_V1_STR, tags=["places"])
app.include_router(imagery.router, prefix=settings.API_V1_STR, tags=["imagery"])
app.include_router(buildings.router, prefix=f"{settings.API_V1_STR}/buildings", tags=["buildings"])
app.include_router(sources.router, prefix=settings.API_V1_STR, tags=["sources"])
app.include_router(assistant.router, prefix=settings.API_V1_STR, tags=["assistant"])
app.include_router(ws.router, prefix=settings.API_V1_STR, tags=["realtime"])

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "contract": "canonical_live_data_envelope_v1",
        "arlington_center": {
            "lng": settings.ARLINGTON_CENTER_LNG,
            "lat": settings.ARLINGTON_CENTER_LAT
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
