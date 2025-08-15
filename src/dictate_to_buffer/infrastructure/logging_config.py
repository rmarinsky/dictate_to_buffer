"""Logging configuration and implementation."""

import logging
import sys
from typing import Optional

from ..core.interfaces import LoggerInterface


class ConsoleLogger(LoggerInterface):
    """
    Console-based logger implementation.

    Follows Interface Segregation Principle - implements only what's needed.
    """

    def __init__(self, name: str = "dictate", level: str = "INFO", verbose: bool = False) -> None:
        """Initialize console logger."""
        self._logger = logging.getLogger(name)
        self._verbose = verbose
        self._setup_logger(level)

    def info(self, message: str) -> None:
        """Log info message."""
        if self._verbose:
            self._logger.info(message)
        else:
            print(message)

    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message with optional exception."""
        if self._verbose and exception:
            self._logger.error(message, exc_info=exception)
        elif self._verbose:
            self._logger.error(message)
        else:
            print(f"Error: {message}")

    def debug(self, message: str) -> None:
        """Log debug message."""
        if self._verbose:
            self._logger.debug(message)

    def warning(self, message: str) -> None:
        """Log warning message."""
        if self._verbose:
            self._logger.warning(message)
        else:
            print(f"Warning: {message}")

    def _setup_logger(self, level: str) -> None:
        """Setup logger configuration."""
        log_level = getattr(logging, level.upper(), logging.INFO)

        # Only configure if no handlers exist (avoid duplicate handlers)
        if not self._logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            self._logger.setLevel(log_level)


class LoggerFactory:
    """Factory for creating logger instances."""

    @staticmethod
    def create_console_logger(verbose: bool = False, level: str = "INFO") -> LoggerInterface:
        """Create a console logger instance."""
        return ConsoleLogger(verbose=verbose, level=level)
