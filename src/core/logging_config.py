"""
Centralized logging configuration for the entire project.

Usage:
    from src.core.logging_config import get_logger
    logger = get_logger(__name__)
    logger.info("Your message here")
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional


class LoggerSetup:
    """Centralized logging setup for the entire project."""

    _instance = None
    _loggers = {}

    def __new__(cls):
        """Singleton pattern to ensure only one instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize logger configuration."""
        if self._initialized:
            return

        self.log_dir = self._ensure_log_directory()
        self._setup_logging()
        self._initialized = True

    @staticmethod
    def _ensure_log_directory() -> Path:
        """Ensure logs directory exists at project root."""
        # Get the project root (parent of src directory)
        project_root = Path(__file__).parent.parent.parent
        logs_dir = project_root / "logs"

        if not logs_dir.exists():
            logs_dir.mkdir(parents=True, exist_ok=True)
            print(f"Created logs directory at: {logs_dir}")

        return logs_dir

    def _setup_logging(self):
        """Configure logging for the entire project."""
        # Define log format
        log_format = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        root_logger.handlers = []

        # 1. File handler for DEBUG and above (detailed logs)
        debug_file = self.log_dir / "debug.log"
        debug_handler = logging.handlers.RotatingFileHandler(
            debug_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8",
        )
        debug_handler.setLevel(logging.DEBUG)
        debug_handler.setFormatter(log_format)
        root_logger.addHandler(debug_handler)

        # 2. File handler for INFO and above
        info_file = self.log_dir / "info.log"
        info_handler = logging.handlers.RotatingFileHandler(
            info_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8",
        )
        info_handler.setLevel(logging.INFO)
        info_handler.setFormatter(log_format)
        root_logger.addHandler(info_handler)

        # 3. File handler for WARNING and above
        warning_file = self.log_dir / "warning.log"
        warning_handler = logging.handlers.RotatingFileHandler(
            warning_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8",
        )
        warning_handler.setLevel(logging.WARNING)
        warning_handler.setFormatter(log_format)
        root_logger.addHandler(warning_handler)

        # 4. File handler for ERROR and above
        error_file = self.log_dir / "error.log"
        error_handler = logging.handlers.RotatingFileHandler(
            error_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding="utf-8",
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(log_format)
        root_logger.addHandler(error_handler)

        # 5. Console handler for development (INFO level)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(fmt="%(levelname)-8s - %(name)s - %(message)s")
        console_handler.setFormatter(console_format)
        root_logger.addHandler(console_handler)

        # Log initialization
        root_logger.info("=" * 70)
        root_logger.info("Logging system initialized")
        root_logger.info(f"Log directory: {self.log_dir}")
        root_logger.info("=" * 70)

    def get_logger(self, name: Optional[str] = None) -> logging.Logger:
        """
        Get or create a logger with the given name.

        Args:
            name: Logger name (typically __name__ from calling module)

        Returns:
            logging.Logger instance
        """
        if name is None:
            return logging.getLogger()

        if name not in self._loggers:
            self._loggers[name] = logging.getLogger(name)

        return self._loggers[name]


# Initialize singleton on module import
_logger_setup = LoggerSetup()


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance for the specified module.

    Args:
        name: Logger name (typically __name__ from calling module)

    Returns:
        logging.Logger instance configured for project logging

    Example:
        from src.core.logging_config import get_logger
        logger = get_logger(__name__)
        logger.info("Application started")
        logger.error("An error occurred", exc_info=True)
    """
    return _logger_setup.get_logger(name)


def get_log_directory() -> Path:
    """Get the logs directory path."""
    return _logger_setup.log_dir


if __name__ == "__main__":
    # Test the logging configuration
    test_logger = get_logger(__name__)

    test_logger.debug("This is a DEBUG message")
    test_logger.info("This is an INFO message")
    test_logger.warning("This is a WARNING message")
    test_logger.error("This is an ERROR message")
    test_logger.critical("This is a CRITICAL message")

    print(f"\n✅ Logs are being written to: {get_log_directory()}")
