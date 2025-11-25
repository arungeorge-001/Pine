"""
Configuration management for the Study Material Generator
"""
from pydantic_settings import BaseSettings
from typing import Literal
from pathlib import Path
import os


# Determine .env file location
# Try multiple locations: current dir, parent dir, app dir
def find_env_file():
    """Find .env file in multiple possible locations"""
    possible_locations = [
        Path.cwd() / ".env",                    # Current working directory
        Path(__file__).parent.parent / ".env",  # Project root (parent of app/)
        Path(__file__).parent / ".env",         # app/ directory
    ]

    for env_path in possible_locations:
        if env_path.exists():
            return str(env_path)

    # Return default if none found (will use environment variables)
    return ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True

    # AI Provider
    ai_provider: Literal["openai", "anthropic"] = "anthropic"

    # OpenAI Configuration
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"

    # Anthropic Configuration
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5-20250929"

    # Pinecone Configuration
    pinecone_api_key: str = ""
    pinecone_environment: str = ""  # Optional: only needed for pod-based indexes (legacy)
    pinecone_index_name: str = "study-materials"
    pinecone_dimension: int = 384

    # Application Settings
    max_file_size_mb: int = 50
    chunk_size: int = 1000
    chunk_overlap: int = 200
    default_learning_level: str = "intermediate"

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = find_env_file()
        case_sensitive = False


settings = Settings()
