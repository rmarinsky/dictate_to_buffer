"""Configuration management following Single Responsibility Principle."""

import os
from dataclasses import dataclass
from typing import Any, Optional

from dotenv import load_dotenv

from ..core.exceptions import ConfigurationError
from ..core.models import AudioQuality, DictationConfig


@dataclass
class ApplicationConfig:
    """Application-wide configuration."""

    openai_api_key: Optional[str] = None
    log_level: str = "INFO"
    temp_dir: Optional[str] = None

    # Audio optimization settings
    ffmpeg_timeout: int = 30
    silence_threshold: float = 0.01
    min_speech_duration: float = 0.5


class ConfigurationManager:
    """
    Manages application configuration from multiple sources.

    Follows Single Responsibility Principle - only handles configuration.
    Follows Open/Closed Principle - can be extended with new config sources.
    """

    def __init__(self) -> None:
        """Initialize configuration manager."""
        self._config: Optional[ApplicationConfig] = None
        self._load_environment()

    def get_application_config(self) -> ApplicationConfig:
        """Get the application configuration."""
        if self._config is None:
            self._config = self._build_config()
        return self._config

    def create_dictation_config(
        self,
        quality: str = "medium",
        max_duration: int = 60,
        enable_optimization: bool = True,
        enable_auto_paste: bool = True,
        verbose: bool = False,
    ) -> DictationConfig:
        """Create dictation configuration from parameters."""
        try:
            audio_quality = AudioQuality(quality)
        except ValueError as e:
            raise ConfigurationError(f"Invalid audio quality: {quality}") from e

        return DictationConfig(
            audio_quality=audio_quality,
            max_duration=max_duration,
            enable_optimization=enable_optimization,
            enable_auto_paste=enable_auto_paste,
            verbose=verbose,
        )

    def validate_configuration(self) -> None:
        """Validate that all required configuration is present."""
        config = self.get_application_config()

        if not config.openai_api_key:
            raise ConfigurationError("OpenAI API key not found. Set OPENAI_API_KEY environment variable.")

    def _load_environment(self) -> None:
        """Load environment variables from .env file."""
        try:
            load_dotenv()
        except Exception:
            # Don't fail if .env file is missing or invalid
            pass

    def _build_config(self) -> ApplicationConfig:
        """Build configuration from environment variables."""
        return ApplicationConfig(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            log_level=os.getenv("DICTATE_LOG_LEVEL", "INFO"),
            temp_dir=os.getenv("DICTATE_TEMP_DIR"),
            ffmpeg_timeout=int(os.getenv("DICTATE_FFMPEG_TIMEOUT", "30")),
            silence_threshold=float(os.getenv("DICTATE_SILENCE_THRESHOLD", "0.01")),
            min_speech_duration=float(os.getenv("DICTATE_MIN_SPEECH_DURATION", "0.5")),
        )


class ConfigFactory:
    """Factory for creating configuration instances."""

    @staticmethod
    def create_manager() -> ConfigurationManager:
        """Create a new configuration manager."""
        return ConfigurationManager()

    @staticmethod
    def create_default_dictation_config() -> DictationConfig:
        """Create default dictation configuration."""
        return DictationConfig()

    @staticmethod
    def from_cli_args(args: Any) -> DictationConfig:
        """Create dictation configuration from CLI arguments."""
        manager = ConfigFactory.create_manager()
        return manager.create_dictation_config(
            quality=args.quality,
            max_duration=args.duration,
            enable_optimization=not args.no_optimize,
            enable_auto_paste=not args.no_paste,
            verbose=args.verbose,
        )
