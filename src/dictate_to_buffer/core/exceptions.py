"""Custom exceptions for the application."""


class DictationError(Exception):
    """Base exception for dictation operations."""

    pass


class AudioRecordingError(DictationError):
    """Exception raised during audio recording."""

    pass


class TranscriptionError(DictationError):
    """Exception raised during transcription."""

    pass


class ClipboardError(DictationError):
    """Exception raised during clipboard operations."""

    pass


class ConfigurationError(DictationError):
    """Exception raised for configuration issues."""

    pass


class PermissionError(DictationError):
    """Exception raised for permission issues."""

    pass


class DependencyError(DictationError):
    """Exception raised when required dependencies are missing."""

    pass
