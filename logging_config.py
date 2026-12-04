
import logging
from logging.handlers import RotatingFileHandler
from functools import wraps

from config import settings


def setup_logging():
    """Configure console and rotating file logging."""

    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)

    if logger.handlers:
        return

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        settings.LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)


def log_tool_execution(func):
    """Log MCP tool execution without exposing input values."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        logger = logging.getLogger("mcp.tools")
        tool_name = func.__name__

        logger.info("Tool started: %s", tool_name)

        try:
            result = func(*args, **kwargs)
            logger.info("Tool completed: %s", tool_name)
            return result

        except Exception:
            logger.exception("Tool failed: %s", tool_name)
            raise

    return wrapper
