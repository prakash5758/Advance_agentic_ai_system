"""
Supabase client initialization and connection utilities.
"""

import os

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SupabaseConfig:
    """Supabase configuration class."""

    HOST = os.getenv("DATABASE_HOST", "db.gwzjsbhalkijlilhpjao.supabase.co")
    PORT = os.getenv("DATABASE_PORT", "5432")
    DATABASE = os.getenv("DATABASE_NAME", "postgres")
    USER = os.getenv("DATABASE_USER", "postgres")
    PASSWORD = os.getenv("DATABASE_PASSWORD", "YOUR-PASSWORD")
    DATABASE_URL = os.getenv(
        "DATABASE_URL", f"postgresql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}"
    )

    PROJECT_URL = os.getenv("project_url", "https://gwzjsbhalkijlilhpjao.supabase.co")
    ANON_KEY = os.getenv("anon_public_key")
    SERVICE_ROLE_KEY = os.getenv("supabase_secret_key")


def get_supabase_connection_string():
    """Get the full Supabase connection string."""
    return SupabaseConfig.DATABASE_URL


def get_supabase_config():
    """Get the Supabase configuration object."""
    return SupabaseConfig


if __name__ == "__main__":
    # Test the connection details
    config = get_supabase_config()
    print(f"Host: {config.HOST}")
    print(f"Port: {config.PORT}")
    print(f"Database: {config.DATABASE}")
    print(f"User: {config.USER}")
    print(f"Project URL: {config.PROJECT_URL}")
    print(f"Connection String: {get_supabase_connection_string()}")
