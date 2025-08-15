"""Abstract interfaces for services following dependency inversion principle."""

from abc import ABC, abstractmethod
from typing import Optional

from .models import ClipboardRequest, RecordingRequest, RecordingResult, TranscriptionRequest, TranscriptionResult


class AudioRecorderInterface(ABC):
    """Interface for audio recording services."""

    @abstractmethod
    def record(self, request: RecordingRequest) -> RecordingResult:
        """Record audio according to the request parameters."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if audio recording is available."""
        pass


class TranscriptionServiceInterface(ABC):
    """Interface for transcription services."""

    @abstractmethod
    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        """Transcribe audio to text."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if transcription service is available."""
        pass


class ClipboardServiceInterface(ABC):
    """Interface for clipboard operations."""

    @abstractmethod
    def copy_and_paste(self, request: ClipboardRequest) -> bool:
        """Copy text to clipboard and optionally paste it."""
        pass

    @abstractmethod
    def get_content(self) -> str:
        """Get current clipboard content."""
        pass


class AudioOptimizerInterface(ABC):
    """Interface for audio optimization services."""

    @abstractmethod
    def optimize(self, input_file: str, quality: int) -> Optional[str]:
        """Optimize audio file and return path to optimized file."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if optimization is available."""
        pass


class FileManagerInterface(ABC):
    """Interface for file management operations."""

    @abstractmethod
    def create_temp_file(self, suffix: str = ".wav") -> str:
        """Create a temporary file and return its path."""
        pass

    @abstractmethod
    def cleanup(self, file_path: str) -> bool:
        """Clean up a file."""
        pass

    @abstractmethod
    def get_file_size(self, file_path: str) -> Optional[int]:
        """Get file size in bytes."""
        pass


class LoggerInterface(ABC):
    """Interface for logging services."""

    @abstractmethod
    def info(self, message: str) -> None:
        """Log info message."""
        pass

    @abstractmethod
    def error(self, message: str, exception: Optional[Exception] = None) -> None:
        """Log error message with optional exception."""
        pass

    @abstractmethod
    def debug(self, message: str) -> None:
        """Log debug message."""
        pass

    @abstractmethod
    def warning(self, message: str) -> None:
        """Log warning message."""
        pass
