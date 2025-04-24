"""
Audio recording functionality for dictate-to-buffer.

This module provides functions to record audio from the microphone
and save it to a file.
"""

import os
import platform
import subprocess
import time
from typing import Any, Callable, Optional

import numpy as np
import sounddevice as sd


class AccessibilityPermissionError(Exception):
    """Exception raised when accessibility permissions are required but not granted.

    This custom exception allows for specific handling of permission issues.
    """


# Default audio parameters
SAMPLE_RATE = 16000  # Hz (standard for speech recognition)
CHANNELS = 1  # Mono (recommended for speech)
DTYPE = np.int16  # 16-bit PCM (standard for WAV files)

# Default audio device (set to None to use system default)
_default_device = None


def record_audio(
    output_file: str,
    stop_check: Optional[Callable[[], bool]] = None,
    max_duration: int = 120,
) -> tuple[bool, Optional[str]]:
    """
    Record audio from the microphone and save it to a file.

    This function records audio until one of the following happens:
    - The user presses Enter, Esc, or Ctrl+C
    - The maximum duration is reached
    - The stop_check function returns True

    Args:
        output_file: Path to the output WAV file.
        stop_check: Optional function that returns True when recording should stop.
        max_duration: Maximum recording duration in seconds.

    Returns:
        A tuple containing:
            - bool: True if recording was successful, False otherwise
            - str: The key used to stop recording ('esc', 'enter', 'ctrl+c', or None)

    Raises:
        AccessibilityPermissionError: If accessibility permissions are required
        OSError: If there are issues with the microphone or file access
    """
    import sys

    import scipy.io.wavfile
    from pynput import keyboard

    # Flag to indicate if recording should stop and which key was used
    recording_interrupted = False
    stop_key = None

    # Callback function for key press events
    def on_press(key: Any) -> Optional[bool]:
        nonlocal recording_interrupted, stop_key
        try:
            # Check for Enter key
            if key == keyboard.Key.enter:
                recording_interrupted = True
                stop_key = "enter"
                return False  # Stop listener
            elif key == keyboard.Key.esc:
                recording_interrupted = True
                stop_key = "esc"
                return False  # Stop listener
            # Check for Ctrl+C key combination (pynput can detect it during recording)
            elif hasattr(key, "char") and key.char == "c" and keyboard._Listener.is_modifier_active(keyboard.Key.ctrl):
                recording_interrupted = True
                stop_key = "ctrl+c"
                return False  # Stop listener
            return None
        except AttributeError:
            return None

    try:
        # Initialize and display recording instructions
        print(f"Recording audio for up to {max_duration} seconds...")
        print("Press Enter or Esc to stop recording early.")
        print("Press Ctrl+C to stop and only copy to clipboard (no paste).")

        # Start keyboard listener for detecting keypresses
        listener = keyboard.Listener(on_press=on_press)
        listener.start()

        # Start recording
        recording = sd.rec(
            int(max_duration * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype=DTYPE,
        )

        # Display countdown and allow for early stopping
        for remaining in range(max_duration, 0, -1):
            sys.stdout.write(f"\rRecording: {remaining} seconds remaining...")
            sys.stdout.flush()
            try:
                # Wait for 1 second but allow interruption
                time.sleep(1)
                # Check if key press interrupted recording
                if recording_interrupted:
                    print(f"\nStopping recording due to key press: {stop_key}")
                    break
            except KeyboardInterrupt:
                print("\nStopping recording due to Ctrl+C...")
                break

        # Wait for recording to complete (in case it wasn't interrupted)
        sd.stop()
        if listener.is_alive():
            listener.stop()
        print("\nRecording complete.")

        # Write to WAV format
        scipy.io.wavfile.write(output_file, SAMPLE_RATE, recording)

        print_audio_file_size(output_file)
        print(f"Audio saved to {output_file}")
        return True, stop_key

    except KeyboardInterrupt:
        print("\nRecording stopped by user (Ctrl+C).")
        # Make sure recording is stopped
        sd.stop()
        # Set stop key to ctrl+c for keyboard interrupt
        stop_key = "ctrl+c"
        # Write whatever was recorded so far
        if "recording" in locals():
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, recording)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file}")
            return True, stop_key
        else:
            print("No audio data recorded")
            return False, stop_key

    except Exception as e:
        if "OSStatus" in str(e):
            print("Error: Could not access the microphone. Please check your permissions.")
            request_microphone_permissions()
        else:
            print(f"Error recording audio: {e}")
        return False, None


def request_microphone_permissions() -> None:
    """
    Request microphone permissions from the user.

    On macOS, this will open the System Preferences to the Privacy & Security
    section where the user can grant microphone permissions.

    For other platforms, it will display instructions to the user.
    """
    if platform.system() == "Darwin":  # macOS
        try:
            # Open System Preferences with the microphone privacy settings
            subprocess.run(
                [
                    "open",
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone",
                ],
                check=True,
            )
            print("\nPlease grant microphone permissions in System Preferences.")
        except subprocess.SubprocessError as e:
            print(f"\nError opening System Preferences: {e}")
            print("Please manually grant microphone permissions in:")
            print("System Preferences > Security & Privacy > Privacy > Microphone")
    else:
        # Generic instructions for other platforms
        print("\nPlease grant microphone permissions for this application.")
        print("Check your operating system's documentation for instructions.")


def request_accessibility_permissions() -> None:
    """
    Request accessibility permissions from the user.

    On macOS, this will open the System Preferences to the Privacy & Security
    section where the user can grant accessibility permissions.
    This is required for keyboard monitoring functionality.

    For other platforms, it will display instructions to the user.
    """
    if platform.system() == "Darwin":  # macOS
        try:
            # Open System Preferences with the accessibility privacy settings
            subprocess.run(
                [
                    "open",
                    "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility",
                ],
                check=True,
            )
            print("\nPlease grant accessibility permissions in System Preferences.")
            print("This is required for keyboard monitoring to stop recording with ESC or ENTER keys.")
        except subprocess.SubprocessError as e:
            print(f"\nError opening System Preferences: {e}")
            print("Please manually grant accessibility permissions in:")
            print("System Preferences > Security & Privacy > Privacy > Accessibility")
    else:
        # Generic instructions for other platforms
        print("\nPlease grant accessibility permissions for this application.")
        print("This is required for keyboard monitoring functionality.")
        print("Check your operating system's documentation for instructions.")


def print_audio_file_size(file_path: str) -> None:
    """
    Print the size of an audio file in a human-readable format.

    Args:
        file_path: Path to the audio file
    """
    try:
        # Get file size in bytes
        file_size_bytes = os.path.getsize(file_path)

        # Format the size in the most appropriate unit
        if file_size_bytes < 1024:
            print(f"File size: {file_size_bytes} bytes")
        else:
            # Convert to KB
            file_size_kb = file_size_bytes / 1024
            if file_size_kb < 1024:
                print(f"Size in KB: {file_size_kb:.2f} KB")
            else:
                # Convert to MB
                file_size_mb = file_size_kb / 1024
                print(f"Size in MB: {file_size_mb:.2f} MB")

    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
    except OSError as e:
        print(f"Error accessing file: {e}")
    except Exception as e:
        print(f"Unexpected error getting file size: {e}")
