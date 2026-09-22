import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Arlington Live"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Arlington Center Reference: Downtown / City Hall
    ARLINGTON_CENTER_LNG: float = -97.1081
    ARLINGTON_CENTER_LAT: float = 32.7357
    
    # Data directories
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data" / "arlington"
    
    # External Routing Engine URLs (with fallback to local graph)
    VALHALLA_URL: str = os.getenv("VALHALLA_URL", "http://localhost:8002/route")
    OSRM_URL: str = os.getenv("OSRM_URL", "https://router.project-osrm.org/route/v1/driving")
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000", "*"]

    model_config = {"case_sensitive": True}

settings = Settings()
