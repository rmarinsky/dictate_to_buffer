"""Dependency injection container."""

from typing import Optional

from ..core.interfaces import (
    AudioRecorderInterface,
    ClipboardServiceInterface,
    FileManagerInterface,
    LoggerInterface,
    TranscriptionServiceInterface,
)
from ..core.orchestrator import DictationOrchestrator
from ..core.video_orchestrator import VideoOrchestrator
from ..services.audio_service import AudioRecorder, FFmpegAudioOptimizer
from ..services.clipboard_service import SystemClipboardService
from ..services.system_info_service import SystemInfoService
from ..services.transcription_service import OpenAITranscriptionService
from ..services.video_extractor_service import VideoExtractorService
from ..utils.file_utils import FileManager
from .config import ApplicationConfig, ConfigurationManager
from .logging_config import LoggerFactory


class ServiceContainer:
    """
    Dependency injection container.

    Follows Dependency Inversion Principle - provides concrete implementations
    for abstract interfaces.
    """

    def __init__(self, config: ApplicationConfig) -> None:
        """Initialize container with application configuration."""
        self._config = config

        # Singletons
        self._logger: Optional[LoggerInterface] = None
        self._file_manager: Optional[FileManagerInterface] = None
        self._audio_recorder: Optional[AudioRecorderInterface] = None
        self._transcription_service: Optional[TranscriptionServiceInterface] = None
        self._clipboard_service: Optional[ClipboardServiceInterface] = None
        self._system_info_service: Optional[SystemInfoService] = None
        self._video_extractor: Optional[VideoExtractorService] = None

    def get_logger(self, verbose: bool = False) -> LoggerInterface:
        """Get logger instance."""
        if self._logger is None:
            self._logger = LoggerFactory.create_console_logger(
                verbose=verbose,
                level=self._config.log_level,
            )
        return self._logger

    def get_file_manager(self) -> FileManagerInterface:
        """Get file manager instance."""
        if self._file_manager is None:
            logger = self.get_logger()
            self._file_manager = FileManager(
                logger=logger,
                temp_dir=self._config.temp_dir,
            )
        return self._file_manager

    def get_audio_recorder(self, verbose: bool = False) -> AudioRecorderInterface:
        """Get audio recorder instance."""
        if self._audio_recorder is None:
            logger = self.get_logger(verbose)
            optimizer = FFmpegAudioOptimizer(
                logger=logger,
                timeout=self._config.ffmpeg_timeout,
            )
            self._audio_recorder = AudioRecorder(
                logger=logger,
                optimizer=optimizer,
            )
        return self._audio_recorder

    def get_transcription_service(self, verbose: bool = False) -> TranscriptionServiceInterface:
        """Get transcription service instance."""
        if self._transcription_service is None:
            logger = self.get_logger(verbose)
            self._transcription_service = OpenAITranscriptionService(
                logger=logger,
                api_key=self._config.openai_api_key,
            )
        return self._transcription_service

    def get_clipboard_service(self, verbose: bool = False) -> ClipboardServiceInterface:
        """Get clipboard service instance."""
        if self._clipboard_service is None:
            logger = self.get_logger(verbose)
            self._clipboard_service = SystemClipboardService(logger=logger)
        return self._clipboard_service

    def get_system_info_service(self, verbose: bool = False) -> SystemInfoService:
        """Get system info service instance."""
        if self._system_info_service is None:
            logger = self.get_logger(verbose)
            self._system_info_service = SystemInfoService(logger=logger)
        return self._system_info_service

    def get_orchestrator(self, verbose: bool = False) -> DictationOrchestrator:
        """Get dictation orchestrator instance."""
        return DictationOrchestrator(
            audio_recorder=self.get_audio_recorder(verbose),
            transcription_service=self.get_transcription_service(verbose),
            clipboard_service=self.get_clipboard_service(verbose),
            file_manager=self.get_file_manager(),
            logger=self.get_logger(verbose),
        )

    def get_video_extractor(self, verbose: bool = False) -> VideoExtractorService:
        """Get video extractor service instance."""
        if self._video_extractor is None:
            logger = self.get_logger(verbose)
            self._video_extractor = VideoExtractorService(
                file_manager=self.get_file_manager(),
                logger=logger,
            )
        return self._video_extractor

    def get_video_orchestrator(self, verbose: bool = False) -> VideoOrchestrator:
        """Get video orchestrator instance."""
        return VideoOrchestrator(
            video_extractor=self.get_video_extractor(verbose),
            transcription_service=self.get_transcription_service(verbose),
            file_manager=self.get_file_manager(),
            logger=self.get_logger(verbose),
        )


class ContainerFactory:
    """Factory for creating service containers."""

    @staticmethod
    def create_container(config_manager: Optional[ConfigurationManager] = None) -> ServiceContainer:
        """Create a new service container."""
        if config_manager is None:
            config_manager = ConfigurationManager()

        app_config = config_manager.get_application_config()
        return ServiceContainer(app_config)
