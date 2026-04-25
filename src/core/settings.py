"""
Application settings configuration.

Load environment variables and provide configuration for the entire application.
Values from .env are loaded here and exposed as module-level constants.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


# ========================
# LLM Configuration
# ========================

# Groq API (Free tier available)
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL: str = "llama-3.3-70b-versatile"  # Latest supported model (check https://console.groq.com for current models)
GROQ_TEMPERATURE: float = 0.7
GROQ_MAX_TOKENS: int = 2048

# Google Gemini (Free tier available)
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL: str = "gemini-1.5-flash"  # Default model
GEMINI_TEMPERATURE: float = 0.7
GEMINI_MAX_TOKENS: int = 2048

# Ollama (Local, open source)
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = "llama2"  # Default model
OLLAMA_TEMPERATURE: float = 0.7
OLLAMA_TIMEOUT: int = 120


# ========================
# Database Configuration
# ========================

DATABASE_HOST: str = os.getenv("DATABASE_HOST", "")
DATABASE_PORT: str = os.getenv("DATABASE_PORT", "5432")
DATABASE_NAME: str = os.getenv("DATABASE_NAME", "postgres")
DATABASE_USER: str = os.getenv("DATABASE_USER", "")
DATABASE_PASSWORD: str = os.getenv("DATABASE_PASSWORD", "")
DATABASE_URL: str = os.getenv("DATABASE_URL", "")


# ========================
# Supabase Configuration
# ========================

SUPABASE_URL: str = os.getenv("project_url", "")
SUPABASE_ANON_KEY: str = os.getenv("anon_public_key", "")
SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("supabase_secret_key", "")


# ========================
# Application Configuration
# ========================

APP_NAME: str = "Advance Agentic AI System"
APP_VERSION: str = "1.0.0"
DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"


def validate_settings() -> dict[str, bool]:
    """
    Validate that all required settings are configured.

    Returns:
        Dictionary with validation status for each component
    """
    validation_status = {
        "groq": bool(GROQ_API_KEY),
        "gemini": bool(GOOGLE_API_KEY),
        "database": bool(DATABASE_HOST and DATABASE_USER and DATABASE_PASSWORD),
        "supabase": bool(SUPABASE_URL and SUPABASE_ANON_KEY),
    }
    return validation_status


if __name__ == "__main__":
    # Test configuration
    status = validate_settings()
    print("Configuration Status:")
    for key, value in status.items():
        print(f"  {key}: {'✓' if value else '✗'}")
