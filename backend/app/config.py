"""
Configuration settings for the Boutique Management System.
"""

import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application settings
    project_name: str = "Revathy Jayanbabu Boutique Management System"
    api_v1_str: str = ""

    # Security settings
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-make-it-very-long-and-random")
    jwt_expiry_secs: int = int(os.getenv("JWT_EXPIRY_SECS", "86400"))  # 24 hours default

    # Database settings
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./boutique_orders_v2.db")

    class Config:
        case_sensitive = True


settings = Settings()
