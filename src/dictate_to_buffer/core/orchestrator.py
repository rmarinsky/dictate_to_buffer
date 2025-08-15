"""Main orchestrator that coordinates the dictation workflow."""

from typing import Optional

from .exceptions import DictationError
from .interfaces import (
    AudioRecorderInterface,
    ClipboardServiceInterface,
    FileManagerInterface,
    LoggerInterface,
    TranscriptionServiceInterface,
)
from .models import (
    ClipboardRequest,
    DictationConfig,
    RecordingRequest,
    RecordingResult,
    StopKey,
    TranscriptionRequest,
    TranscriptionResult,
)


class DictationOrchestrator:
    """
    Orchestrates the complete dictation workflow.

    Follows Single Responsibility Principle - only responsible for coordinating services.
    Follows Dependency Inversion - depends on abstractions, not concrete implementations.
    """

    def __init__(
        self,
        audio_recorder: AudioRecorderInterface,
        transcription_service: TranscriptionServiceInterface,
        clipboard_service: ClipboardServiceInterface,
        file_manager: FileManagerInterface,
        logger: LoggerInterface,
    ) -> None:
        """Initialize orchestrator with injected dependencies."""
        self._audio_recorder = audio_recorder
        self._transcription_service = transcription_service
        self._clipboard_service = clipboard_service
        self._file_manager = file_manager
        self._logger = logger

    def execute_dictation(self, config: DictationConfig) -> bool:
        """
        Execute the complete dictation workflow.

        Returns:
            True if successful, False otherwise
        """
        audio_file: Optional[str] = None

        try:
            self._logger.info("Starting dictation workflow")

            # Validate preconditions
            self._validate_services()

            # Create temporary file
            audio_file = self._file_manager.create_temp_file()
            self._logger.debug(f"Created temporary file: {audio_file}")

            # Record audio
            recording_result = self._record_audio(audio_file, config)
            if not recording_result.success:
                return False

            # Transcribe audio
            transcription_result = self._transcribe_audio(recording_result.audio_file or audio_file)
            if not transcription_result.success:
                return False

            # Handle clipboard operations
            self._handle_clipboard(transcription_result.text, recording_result.stop_key, config)

            self._logger.info("Dictation workflow completed successfully")
            return True

        except Exception as e:
            self._logger.error(f"Dictation workflow failed: {e}", e)
            return False

        finally:
            # Clean up temporary files
            if audio_file:
                self._file_manager.cleanup(audio_file)
                self._logger.debug(f"Cleaned up temporary file: {audio_file}")

    def _validate_services(self) -> None:
        """Validate that all required services are available."""
        if not self._audio_recorder.is_available():
            raise DictationError("Audio recording service is not available")

        if not self._transcription_service.is_available():
            raise DictationError("Transcription service is not available")

    def _record_audio(self, audio_file: str, config: DictationConfig) -> RecordingResult:
        """Record audio using the configured settings."""
        self._logger.info("Starting audio recording")

        request = RecordingRequest(
            max_duration=config.max_duration,
            audio_config=config.to_audio_config(),
            enable_optimization=config.enable_optimization,
            output_file=audio_file,
        )

        result = self._audio_recorder.record(request)

        if result.success:
            self._logger.info(f"Audio recorded successfully. Speech duration: {result.speech_duration:.1f}s")
            if not result.has_speech:
                self._logger.warning("Low speech activity detected")
        else:
            self._logger.error(f"Audio recording failed: {result.error_message}")

        return result

    def _transcribe_audio(self, audio_file: str) -> TranscriptionResult:
        """Transcribe the recorded audio."""
        self._logger.info("Starting transcription")

        request = TranscriptionRequest(audio_file=audio_file)
        result = self._transcription_service.transcribe(request)

        if result.success:
            self._logger.info(f"Transcription successful: '{result.text[:50]}...'")
        else:
            self._logger.error(f"Transcription failed: {result.error_message}")

        return result

    def _handle_clipboard(self, text: str, stop_key: Optional[StopKey], config: DictationConfig) -> None:
        """Handle clipboard operations based on configuration and stop key."""
        auto_paste = self._should_auto_paste(stop_key, config)

        request = ClipboardRequest(
            text=text,
            auto_paste=auto_paste,
            stop_key=stop_key,
        )

        success = self._clipboard_service.copy_and_paste(request)
        if success:
            action = "copied and pasted" if auto_paste else "copied to clipboard"
            self._logger.info(f"Text {action} successfully")
        else:
            self._logger.error("Clipboard operation failed")

    def _should_auto_paste(self, stop_key: Optional[StopKey], config: DictationConfig) -> bool:
        """Determine if text should be auto-pasted based on stop key and configuration."""
        if not config.enable_auto_paste:
            return False

        if stop_key in [StopKey.ESC, StopKey.ENTER]:
            return True

        return False
