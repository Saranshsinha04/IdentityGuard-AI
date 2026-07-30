"""
Application configuration settings.
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "IdentityGuard AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # API
    API_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Model Settings
    DEFAULT_MODEL: str = "florence2"
    MODEL_CACHE_DIR: str = "./models/cache"
    DEVICE: str = "cuda"  # or "cpu"
    
    # Model Paths
    FLORENCE2_MODEL: str = "microsoft/Florence-2-large"
    QWEN2_VL_MODEL: str = "Qwen/Qwen2.5-VL-7B-Instruct"
    
    # Image Processing
    MAX_IMAGE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".pdf", ".tiff", ".bmp"}
    MIN_IMAGE_DIMENSION: int = 100
    MAX_IMAGE_DIMENSION: int = 4096
    
    # Quality Thresholds
    MIN_BLUR_SCORE: float = 50.0
    MIN_BRIGHTNESS: float = 20.0
    MAX_BRIGHTNESS: float = 240.0
    
    # Validation
    CONFIDENCE_THRESHOLD: float = 0.7
    FRAUD_THRESHOLD: float = 0.6
    
    # Face Recognition
    FACE_SIMILARITY_THRESHOLD: float = 0.4
    FACE_MODEL: str = "buffalo_l"  # InsightFace model
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    # Paths
    UPLOAD_DIR: str = "./uploads"
    TEMP_DIR: str = "./temp"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
