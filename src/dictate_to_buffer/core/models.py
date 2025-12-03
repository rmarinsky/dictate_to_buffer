"""Domain models and data structures."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class AudioQuality(Enum):
    """Audio quality presets."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class StopKey(Enum):
    """Keys that can stop recording."""

    ESC = "esc"
    ENTER = "enter"
    CTRL_C = "ctrl+c"


@dataclass(frozen=True)
class AudioConfig:
    """Audio recording configuration."""

    sample_rate: int
    bitrate: int
    channels: int = 1
    dtype: str = "int16"

    @classmethod
    def from_quality(cls, quality: AudioQuality) -> "AudioConfig":
        """Create audio config from quality preset."""
        configs = {
            AudioQuality.HIGH: cls(sample_rate=22050, bitrate=64),
            AudioQuality.MEDIUM: cls(sample_rate=16000, bitrate=32),
            AudioQuality.LOW: cls(sample_rate=12000, bitrate=24),
        }
        return configs[quality]


@dataclass
class RecordingRequest:
    """Request for audio recording."""

    max_duration: int
    audio_config: AudioConfig
    enable_optimization: bool = True
    output_file: Optional[str] = None


@dataclass
class RecordingResult:
    """Result of audio recording operation."""

    success: bool
    audio_file: Optional[str] = None
    stop_key: Optional[StopKey] = None
    speech_duration: Optional[float] = None
    error_message: Optional[str] = None

    @property
    def has_speech(self) -> bool:
        """Check if recording contains speech."""
        return self.speech_duration is not None and self.speech_duration > 0.5


@dataclass
class TranscriptionRequest:
    """Request for audio transcription."""

    audio_file: str
    language: Optional[str] = None


@dataclass
class TranscriptionResult:
    """Result of transcription operation."""

    success: bool
    text: str = ""
    error_message: Optional[str] = None


@dataclass
class ClipboardRequest:
    """Request for clipboard operation."""

    text: str
    auto_paste: bool = False
    stop_key: Optional[StopKey] = None


@dataclass
class DictationConfig:
    """Complete dictation configuration."""

    audio_quality: AudioQuality = AudioQuality.MEDIUM
    max_duration: int = 60
    enable_optimization: bool = True
    enable_auto_paste: bool = True
    verbose: bool = False

    def to_audio_config(self) -> AudioConfig:
        """Convert to audio configuration."""
        return AudioConfig.from_quality(self.audio_quality)


@dataclass
class VideoProcessingRequest:
    """Request for video processing."""

    video_file: str
    output_file: Optional[str] = None
    audio_quality: AudioQuality = AudioQuality.MEDIUM


@dataclass
class VideoProcessingResult:
    """Result of video processing operation."""

    success: bool
    output_file: Optional[str] = None
    transcription_text: str = ""
    error_message: Optional[str] = None
