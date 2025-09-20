"""
Configuration management for MACE
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # AI Services
    OPENAI_API_KEY: Optional[str] = Field(None, env="OPENAI_API_KEY")
    HUGGINGFACE_API_KEY: Optional[str] = Field(None, env="HUGGINGFACE_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    
    # Database
    DATABASE_URL: str = Field("sqlite:///./mace.db", env="DATABASE_URL")
    REDIS_URL: str = Field("redis://localhost:6379", env="REDIS_URL")
    
    # Server
    HOST: str = Field("0.0.0.0", env="HOST")
    PORT: int = Field(8000, env="PORT")
    DEBUG: bool = Field(True, env="DEBUG")
    SECRET_KEY: str = Field("your-secret-key-change-in-production", env="SECRET_KEY")
    
    # Frontend
    NEXT_PUBLIC_API_URL: str = Field("http://localhost:8000", env="NEXT_PUBLIC_API_URL")
    NEXT_PUBLIC_WS_URL: str = Field("ws://localhost:8000", env="NEXT_PUBLIC_WS_URL")
    
    # Agent Configuration
    MAX_AGENTS: int = Field(10, env="MAX_AGENTS")
    AGENT_TIMEOUT: int = Field(30, env="AGENT_TIMEOUT")
    CONVERSATION_TIMEOUT: int = Field(300, env="CONVERSATION_TIMEOUT")
    
    # Analytics
    ENABLE_ANALYTICS: bool = Field(True, env="ENABLE_ANALYTICS")
    METRICS_RETENTION_DAYS: int = Field(30, env="METRICS_RETENTION_DAYS")
    
    # Environment
    ENVIRONMENT: str = Field("development", env="ENVIRONMENT")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings (singleton)"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
