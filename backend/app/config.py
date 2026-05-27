"""
Application Configuration
Manages all configuration settings using Pydantic Settings
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application Info
    APP_NAME: str = "Aastha Hospitals"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./hospital.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production-use-openssl-rand-hex-32"
    SESSION_EXPIRE_HOURS: int = 24
    ALGORITHM: str = "HS256"
    
    # AI Triage Agent
    TRIAGE_AGENT_URL: str = "http://localhost:11434"
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    # Token Assignment
    PRIORITY_TOKEN_START: int = 1
    PRIORITY_TOKEN_END: int = 19
    REGULAR_TOKEN_START: int = 20
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()

# Made with Bob
