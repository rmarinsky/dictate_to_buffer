"""File management utilities."""

import os
import tempfile
from typing import Optional

from ..core.interfaces import FileManagerInterface, LoggerInterface


class FileManager(FileManagerInterface):
    """
    File management service implementation.

    Follows Single Responsibility Principle - only handles file operations.
    """

    def __init__(self, logger: LoggerInterface, temp_dir: Optional[str] = None) -> None:
        """Initialize file manager."""
        self._logger = logger
        self._temp_dir = temp_dir

    def create_temp_file(self, suffix: str = ".wav") -> str:
        """Create a temporary file and return its path."""
        try:
            temp_file = tempfile.NamedTemporaryFile(
                suffix=suffix,
                delete=False,
                dir=self._temp_dir,
            )
            temp_file.close()

            self._logger.debug(f"Created temporary file: {temp_file.name}")
            return temp_file.name

        except Exception as e:
            self._logger.error(f"Failed to create temporary file: {e}", e)
            raise

    def cleanup(self, file_path: str) -> bool:
        """Clean up a file."""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                self._logger.debug(f"Cleaned up file: {file_path}")
                return True
            return False

        except Exception as e:
            self._logger.warning(f"Failed to cleanup file {file_path}: {e}")
            return False

    def get_file_size(self, file_path: str) -> Optional[int]:
        """Get file size in bytes."""
        try:
            return os.path.getsize(file_path)
        except Exception as e:
            self._logger.warning(f"Failed to get file size for {file_path}: {e}")
            return None
