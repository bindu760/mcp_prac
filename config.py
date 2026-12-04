
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


class Settings:
    """Central application configuration."""

    APP_NAME = "MCP Personal Task Assistant"
    APP_VERSION = "3.0.0"

    # Groq configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    # Database configuration
    DATABASE_PATH = BASE_DIR / "tasks.db"

    # Logging configuration
    LOG_DIR = BASE_DIR / "logs"
    LOG_FILE = LOG_DIR / "app.log"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

    @classmethod
    def validate(cls):
        """Validate required application settings."""

        if not cls.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        if cls.LOG_LEVEL not in {
            "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
        }:
            raise ValueError(
                f"Invalid LOG_LEVEL: {cls.LOG_LEVEL}"
            )


settings = Settings()
