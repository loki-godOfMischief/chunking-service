"""Configuration management for the application."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/rag_db"
    
    # OpenAI
    openai_api_key: str
    
    # LlamaParse
    llama_cloud_api_key: Optional[str] = None
    
    # Application
    app_name: str = "Edu-Tech RAG Backend"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Vector Store
    vector_dimension: int = 1536  # text-embedding-3-small dimension
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
