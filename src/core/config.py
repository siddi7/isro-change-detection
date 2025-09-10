"""Configuration settings for the ISRO Change Detection System."""
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseSettings, Field, validator

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent.parent.parent


class Settings(BaseSettings):
    """Application settings with validation and type hints."""
    # Application settings
    DEBUG: bool = Field(False, env="DEBUG")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    
    # Bhoonidhi API credentials
    BH_USER_ID: str = Field(..., env="BH_USER_ID")
    BH_PASSWORD: str = Field(..., env="BH_PASSWORD")
    
    # API settings
    API_HOST: str = Field("0.0.0.0", env="API_HOST")
    API_PORT: int = Field(8000, env="API_PORT")
    API_WORKERS: int = Field(4, env="API_WORKERS")
    API_RELOAD: bool = Field(True, env="API_RELOAD")
    
    # Path settings
    DATA_DIR: Path = Field(BASE_DIR / "data", env="DATA_DIR")
    MODELS_DIR: Path = Field(BASE_DIR / "models", env="MODELS_DIR")
    CACHE_DIR: Path = Field(BASE_DIR / ".cache", env="CACHE_DIR")
    
    # Model parameters
    DEFAULT_BATCH_SIZE: int = Field(8, env="DEFAULT_BATCH_SIZE")
    DEFAULT_IMAGE_SIZE: int = Field(512, env="DEFAULT_IMAGE_SIZE")
    
    # Map configuration
    DEFAULT_MAP_CENTER_LAT: float = Field(20.5937, env="DEFAULT_MAP_CENTER_LAT")
    DEFAULT_MAP_CENTER_LON: float = Field(78.9629, env="DEFAULT_MAP_CENTER_LON")
    DEFAULT_MAP_ZOOM: int = Field(5, env="DEFAULT_MAP_ZOOM")
    
    # Cache settings
    CACHE_TTL: int = Field(86400, env="CACHE_TTL")  # 24 hours in seconds
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    @validator("DATA_DIR", "MODELS_DIR", "CACHE_DIR", pre=True)
    def ensure_directories_exist(cls, v):
        """Ensure directories exist and are absolute paths."""
        path = Path(v).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path


# Create settings instance
settings = Settings()

# Create necessary directories
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.MODELS_DIR.mkdir(parents=True, exist_ok=True)
settings.CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Export settings
__all__ = ["settings"]
