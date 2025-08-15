"""Audio recording service implementation."""

import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Optional

import numpy as np
import scipy.io.wavfile
import sounddevice as sd
from pynput import keyboard

from ..core.exceptions import AudioRecordingError, PermissionError
from ..core.interfaces import AudioOptimizerInterface, AudioRecorderInterface, LoggerInterface
from ..core.models import RecordingRequest, RecordingResult, StopKey


class AudioRecorder(AudioRecorderInterface):
    """
    Audio recording service implementation.

    Follows Single Responsibility Principle - only handles audio recording.
    """

    def __init__(self, logger: LoggerInterface, optimizer: Optional[AudioOptimizerInterface] = None) -> None:
        """Initialize audio recorder with dependencies."""
        self._logger = logger
        self._optimizer = optimizer

    def record(self, request: RecordingRequest) -> RecordingResult:
        """Record audio according to the request parameters."""
        try:
            self._logger.debug(f"Starting audio recording with duration: {request.max_duration}s")

            output_file = request.output_file or self._create_temp_file()

            # Record audio
            success, stop_key_str, audio_data = self._record_audio_data(request)

            if not success:
                return RecordingResult(success=False, error_message="Audio recording failed")

            # Save audio to file
            self._save_audio_file(audio_data, output_file, request.audio_config.sample_rate)

            # Analyze speech activity
            speech_duration = self._analyze_speech_activity(audio_data, request.audio_config.sample_rate)

            # Optimize if requested and available
            final_file = output_file
            if request.enable_optimization and self._optimizer and self._optimizer.is_available():
                optimized_file = self._optimizer.optimize(output_file, request.audio_config.sample_rate)
                if optimized_file and optimized_file != output_file:
                    final_file = optimized_file
                    # Clean up original
                    try:
                        os.unlink(output_file)
                    except OSError:
                        pass

            stop_key = self._parse_stop_key(stop_key_str)

            return RecordingResult(
                success=True,
                audio_file=final_file,
                stop_key=stop_key,
                speech_duration=speech_duration,
            )

        except Exception as e:
            self._logger.error(f"Audio recording failed: {e}", e)
            return RecordingResult(success=False, error_message=str(e))

    def is_available(self) -> bool:
        """Check if audio recording is available."""
        try:
            # Test if we can access the audio subsystem
            devices = sd.query_devices()
            return len(devices) > 0
        except Exception:
            return False

    def _record_audio_data(self, request: RecordingRequest) -> tuple[bool, Optional[str], Optional[np.ndarray]]:
        """Record audio data from microphone."""
        recording_interrupted = False
        stop_key = None

        def on_press(key: Any) -> Optional[bool]:
            nonlocal recording_interrupted, stop_key
            try:
                if key == keyboard.Key.enter:
                    recording_interrupted = True
                    stop_key = "enter"
                    return False
                elif key == keyboard.Key.esc:
                    recording_interrupted = True
                    stop_key = "esc"
                    return False
                elif hasattr(key, "char") and key.char == "c":
                    # Note: This is simplified - full Ctrl+C detection is more complex
                    recording_interrupted = True
                    stop_key = "ctrl+c"
                    return False
            except AttributeError:
                pass
            return None

        try:
            self._logger.info(f"Recording audio for up to {request.max_duration} seconds...")
            self._logger.info("Press Enter or Esc to stop recording early.")

            listener = keyboard.Listener(on_press=on_press)
            listener.start()

            # Start recording
            recording = sd.rec(
                int(request.max_duration * request.audio_config.sample_rate),
                samplerate=request.audio_config.sample_rate,
                channels=request.audio_config.channels,
                dtype=np.int16,
            )

            # Wait for completion or interruption
            for remaining in range(request.max_duration, 0, -1):
                print(f"\rRecording: {remaining} seconds remaining...", end="", flush=True)
                time.sleep(1)
                if recording_interrupted:
                    self._logger.info(f"\nStopping recording due to key press: {stop_key}")
                    break

            sd.stop()
            if listener.is_alive():
                listener.stop()

            print("\nRecording complete.")
            return True, stop_key, recording

        except KeyboardInterrupt:
            self._logger.info("\nRecording stopped by user (Ctrl+C).")
            sd.stop()
            return True, "ctrl+c", recording if "recording" in locals() else None

        except Exception as e:
            if "OSStatus" in str(e):
                raise PermissionError("Could not access microphone. Check permissions.") from e
            raise AudioRecordingError(f"Recording failed: {e}") from e

    def _save_audio_file(self, audio_data: np.ndarray, output_file: str, sample_rate: int) -> None:
        """Save audio data to file."""
        try:
            scipy.io.wavfile.write(output_file, sample_rate, audio_data)
            file_size = os.path.getsize(output_file)
            self._logger.debug(f"Audio saved to {output_file} ({file_size / 1024:.1f} KB)")
        except Exception as e:
            raise AudioRecordingError(f"Failed to save audio file: {e}") from e

    def _analyze_speech_activity(self, audio_data: np.ndarray, sample_rate: int) -> float:
        """Analyze audio for speech activity and return duration in seconds."""
        if len(audio_data) == 0:
            return 0.0

        # Convert to float for analysis
        audio_float = audio_data.astype(np.float32) / np.iinfo(np.int16).max

        # Analyze in 100ms windows
        window_size = int(0.1 * sample_rate)
        hop_size = window_size // 2

        speech_frames = 0
        total_frames = 0
        silence_threshold = 0.01

        for i in range(0, len(audio_float) - window_size, hop_size):
            window = audio_float[i : i + window_size]
            energy = np.sqrt(np.mean(window**2))

            if energy > silence_threshold:
                speech_frames += 1
            total_frames += 1

        if total_frames == 0:
            return 0.0

        return (speech_frames * hop_size) / sample_rate

    def _parse_stop_key(self, stop_key_str: Optional[str]) -> Optional[StopKey]:
        """Parse stop key string to enum."""
        if not stop_key_str:
            return None

        mapping = {
            "esc": StopKey.ESC,
            "enter": StopKey.ENTER,
            "ctrl+c": StopKey.CTRL_C,
        }

        return mapping.get(stop_key_str)

    def _create_temp_file(self) -> str:
        """Create a temporary audio file."""
        temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        temp_file.close()
        return temp_file.name


class FFmpegAudioOptimizer(AudioOptimizerInterface):
    """
    FFmpeg-based audio optimizer.

    Follows Single Responsibility Principle - only handles audio optimization.
    """

    def __init__(self, logger: LoggerInterface, timeout: int = 30) -> None:
        """Initialize optimizer with dependencies."""
        self._logger = logger
        self._timeout = timeout

    def optimize(self, input_file: str, sample_rate: int) -> Optional[str]:
        """Optimize audio file using FFmpeg."""
        if not self.is_available():
            self._logger.warning("FFmpeg not available, skipping optimization")
            return input_file

        try:
            input_path = Path(input_file)
            output_file = str(input_path.with_suffix(".mp3"))

            cmd = [
                "ffmpeg",
                "-y",
                "-i",
                input_file,
                "-acodec",
                "mp3",
                "-ar",
                str(sample_rate),
                "-ab",
                "32k",
                "-ac",
                "1",
                "-map_metadata",
                "-1",
                output_file,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=self._timeout)

            if result.returncode == 0 and os.path.exists(output_file):
                original_size = os.path.getsize(input_file)
                optimized_size = os.path.getsize(output_file)
                compression_ratio = (1 - optimized_size / original_size) * 100

                self._logger.debug(f"Audio optimized: {compression_ratio:.1f}% size reduction")
                return output_file
            else:
                self._logger.warning(f"FFmpeg optimization failed: {result.stderr}")
                return input_file

        except subprocess.TimeoutExpired:
            self._logger.warning("FFmpeg optimization timed out")
            return input_file
        except Exception as e:
            self._logger.warning(f"Audio optimization failed: {e}")
            return input_file

    def is_available(self) -> bool:
        """Check if FFmpeg is available."""
        try:
            subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=5)
            return True
        except (subprocess.SubprocessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
