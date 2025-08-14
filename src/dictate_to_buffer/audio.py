"""
Audio recording functionality for dictate-to-buffer.

This module provides functions to record audio from the microphone
or system audio and save it to a file. It also supports recording from
both sources simultaneously and mixing them into a single output file.
"""

import os
import platform
import subprocess
import threading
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


def list_audio_devices() -> list[dict[str, Any]]:
    """
    List all available audio devices.

    This function prints information about all available audio input devices,
    which can be useful for identifying system audio devices.

    Returns:
        list: A list of dictionaries containing device information
    """
    devices = sd.query_devices()
    print("\nAvailable audio input devices:")
    print("-" * 50)

    input_devices = []
    for i, device in enumerate(devices):
        if device["max_input_channels"] > 0:
            print(f"Device {i}: {device['name']}")
            print(f"  Channels: {device['max_input_channels']}")
            print(f"  Sample Rate: {device['default_samplerate']}")
            print("-" * 50)
            input_devices.append(device)

    if not input_devices:
        print("No input devices found.")

    return input_devices


def record_audio(
    output_file: str,
    stop_check: Optional[Callable[[], bool]] = None,
    max_duration: int = 120,
    device: Optional[int] = None,
    is_system_audio: bool = False,
) -> tuple[bool, Optional[str]]:
    """
    Record audio from the microphone or system audio and save it to a file.

    This function records audio until one of the following happens:
    - The user presses Enter, Esc, or Ctrl+C
    - The maximum duration is reached
    - The stop_check function returns True

    Args:
        output_file: Path to the output WAV file.
        stop_check: Optional function that returns True when recording should stop.
        max_duration: Maximum recording duration in seconds.
        device: Optional device ID to use for recording. If None, uses the system default.
        is_system_audio: If True, indicates that we're recording system audio rather than microphone.
                         This is used for display purposes and to provide appropriate instructions.

    Returns:
        A tuple containing:
            - bool: True if recording was successful, False otherwise
            - str: The key used to stop recording ('esc', 'enter', 'ctrl+c', or None)

    Raises:
        AccessibilityPermissionError: If accessibility permissions are required
        OSError: If there are issues with the audio device or file access

    Note:
        To record system audio on macOS, you need to set up a virtual audio device like BlackHole,
        Soundflower, or Loopback. Then, set your system audio output to that device and specify
        the same device ID when calling this function.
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
        source_type = "system audio" if is_system_audio else "microphone"
        print(f"Recording {source_type} for up to {max_duration} seconds...")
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
            device=device,  # Use the specified device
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
            if is_system_audio:
                print("Error: Could not access the audio device. Please check your device settings.")
                print("If you're trying to record system audio, make sure you have set up a virtual audio device")
                print("like BlackHole, Soundflower, or Loopback, and that your system audio is routed to it.")
                print("\nCommon issues:")
                print("1. The virtual audio device is not installed correctly")
                print("2. System audio is not routed to the virtual device")
                print("3. Applications like Apple Music or Chrome may need specific configuration:")
                print("   - In Chrome: Settings > Advanced > System > Use system audio device")
                print("   - In Apple Music: Music > Settings > Playback > Output Device")
                print("\nTry setting up a Multi-Output Device in Audio MIDI Setup (Applications > Utilities)")
                print("to route audio to both your speakers and the virtual device.")
                print("\nYou can use the --list-devices flag to see available audio devices.")
            else:
                print("Error: Could not access the microphone. Please check your permissions.")
                request_microphone_permissions()
        elif "Invalid device" in str(e) or "Device not found" in str(e):
            print(f"Error: Invalid audio device. {e}")
            print("Use the --list-devices flag to see available audio devices.")
        elif "No input devices found" in str(e):
            print("Error: No audio input devices were found on your system.")
            print("Please check that your microphone or virtual audio device is properly connected.")
        else:
            print(f"Error recording audio: {e}")
            print("If you're trying to record system audio from applications like Apple Music or Chrome,")
            print("please refer to the README for detailed setup instructions.")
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


def record_audio_mixed(
    output_file: str,
    stop_check: Optional[Callable[[], bool]] = None,
    max_duration: int = 120,
    mic_device: Optional[int] = None,
    system_device: Optional[int] = None,
) -> tuple[bool, Optional[str]]:
    """
    Record audio from both microphone and system audio simultaneously and save it to a file.

    This function records audio from both sources until one of the following happens:
    - The user presses Enter, Esc, or Ctrl+C
    - The maximum duration is reached
    - The stop_check function returns True

    Args:
        output_file: Path to the output WAV file.
        stop_check: Optional function that returns True when recording should stop.
        max_duration: Maximum recording duration in seconds.
        mic_device: Optional device ID to use for microphone recording. If None, uses the system default.
        system_device: Optional device ID to use for system audio recording.

    Returns:
        A tuple containing:
            - bool: True if recording was successful, False otherwise
            - str: The key used to stop recording ('esc', 'enter', 'ctrl+c', or None)

    Raises:
        AccessibilityPermissionError: If accessibility permissions are required
        OSError: If there are issues with the audio devices or file access

    Note:
        To record system audio on macOS, you need to set up a virtual audio device like BlackHole,
        Soundflower, or Loopback. Then, set your system audio output to that device and specify
        the same device ID for system_device.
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

    # Arrays to store the recorded data from each source
    mic_data = None
    system_data = None
    recording_complete = threading.Event()

    # Function to record from a specific device
    def record_from_device(device: Optional[int], is_mic: bool = True) -> None:
        nonlocal mic_data, system_data
        try:
            # Create a buffer to store the recorded data
            buffer = np.zeros((int(max_duration * SAMPLE_RATE), CHANNELS), dtype=DTYPE)

            # Create a callback function for the input stream
            def callback(indata: np.ndarray, frames: int, time: Any, status: Any) -> None:
                nonlocal buffer
                if status:
                    print(f"{'Microphone' if is_mic else 'System audio'} status: {status}")
                # Calculate the current position in the buffer
                current_frame = int((time.inputBufferAdcTime * SAMPLE_RATE) % (max_duration * SAMPLE_RATE))
                # Ensure we don't go out of bounds
                end_frame = min(current_frame + frames, int(max_duration * SAMPLE_RATE))
                # Copy the data to the buffer
                buffer[current_frame:end_frame] = indata[: end_frame - current_frame]

            # Create and start the input stream
            with sd.InputStream(
                samplerate=SAMPLE_RATE, channels=CHANNELS, dtype=DTYPE, device=device, callback=callback
            ):
                # Wait until recording is complete
                recording_complete.wait()

            # Store the recorded data
            if is_mic:
                mic_data = buffer.copy()
            else:
                system_data = buffer.copy()

        except Exception as e:
            source_type = "microphone" if is_mic else "system audio"
            print(f"Error recording from {source_type}: {e}")
            if "OSStatus" in str(e):
                if not is_mic:
                    print("Error: Could not access the system audio device. Please check your device settings.")
                    print("If you're trying to record system audio, make sure you have set up a virtual audio device")
                    print("like BlackHole, Soundflower, or Loopback, and that your system audio is routed to it.")
                    print("\nCommon issues:")
                    print("1. The virtual audio device is not installed correctly")
                    print("2. System audio is not routed to the virtual device")
                    print("3. Applications like Apple Music or Chrome may need specific configuration:")
                    print("   - In Chrome: Settings > Advanced > System > Use system audio device")
                    print("   - In Apple Music: Music > Settings > Playback > Output Device")
                    print("\nTry setting up a Multi-Output Device in Audio MIDI Setup (Applications > Utilities)")
                    print("to route audio to both your speakers and the virtual device.")
                else:
                    print("Error: Could not access the microphone. Please check your permissions.")
                    request_microphone_permissions()
            elif "Invalid device" in str(e) or "Device not found" in str(e):
                print(f"Error: Invalid audio device. {e}")
                print("Use the --list-devices flag to see available audio devices.")
            elif "No input devices found" in str(e):
                print(f"Error: No {'microphone' if is_mic else 'system audio'} input devices were found.")
                print("Please check that your device is properly connected and configured.")

    try:
        # Initialize and display recording instructions
        print(f"Recording from both microphone and system audio for up to {max_duration} seconds...")
        print("Press Enter or Esc to stop recording early.")
        print("Press Ctrl+C to stop and only copy to clipboard (no paste).")

        # Start keyboard listener for detecting keypresses
        listener = keyboard.Listener(on_press=on_press)
        listener.start()

        # Create and start threads for recording from each device
        mic_thread = threading.Thread(target=record_from_device, args=(mic_device, True))
        system_thread = threading.Thread(target=record_from_device, args=(system_device, False))

        mic_thread.start()
        system_thread.start()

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
                recording_interrupted = True
                stop_key = "ctrl+c"
                break

        # Signal that recording is complete
        recording_complete.set()

        # Wait for recording threads to complete
        mic_thread.join()
        system_thread.join()

        # Stop the keyboard listener
        if listener.is_alive():
            listener.stop()

        print("\nRecording complete.")

        # Mix the audio from both sources
        if mic_data is not None and system_data is not None:
            # Mix the audio (simple average to avoid clipping)
            mixed_data = (mic_data.astype(np.float32) + system_data.astype(np.float32)) / 2
            # Convert back to original dtype
            mixed_data = mixed_data.astype(DTYPE)
            # Write to WAV format
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, mixed_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file}")
            return True, stop_key
        elif mic_data is not None:
            # Only microphone data was recorded
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, mic_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file} (microphone only)")
            return True, stop_key
        elif system_data is not None:
            # Only system audio data was recorded
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, system_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file} (system audio only)")
            return True, stop_key
        else:
            print("No audio data recorded")
            return False, stop_key

    except KeyboardInterrupt:
        print("\nRecording stopped by user (Ctrl+C).")
        # Signal that recording is complete
        recording_complete.set()
        # Set stop key to ctrl+c for keyboard interrupt
        stop_key = "ctrl+c"

        # Wait for recording threads to complete
        if "mic_thread" in locals() and mic_thread.is_alive():
            mic_thread.join()
        if "system_thread" in locals() and system_thread.is_alive():
            system_thread.join()

        # Write whatever was recorded so far
        if mic_data is not None and system_data is not None:
            # Mix the audio (simple average to avoid clipping)
            mixed_data = (mic_data.astype(np.float32) + system_data.astype(np.float32)) / 2
            # Convert back to original dtype
            mixed_data = mixed_data.astype(DTYPE)
            # Write to WAV format
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, mixed_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file}")
            return True, stop_key
        elif mic_data is not None:
            # Only microphone data was recorded
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, mic_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file} (microphone only)")
            return True, stop_key
        elif system_data is not None:
            # Only system audio data was recorded
            scipy.io.wavfile.write(output_file, SAMPLE_RATE, system_data)
            print_audio_file_size(output_file)
            print(f"Audio saved to {output_file} (system audio only)")
            return True, stop_key
        else:
            print("No audio data recorded")
            return False, stop_key

    except Exception as e:
        # Signal that recording is complete to stop any running threads
        recording_complete.set()

        # Wait for recording threads to complete if they exist
        if "mic_thread" in locals() and mic_thread.is_alive():
            mic_thread.join()
        if "system_thread" in locals() and system_thread.is_alive():
            system_thread.join()

        print(f"Error recording audio: {e}")

        # Provide additional guidance for system audio issues
        if "system" in str(e).lower() or system_device is not None:
            print("\nIf you're having trouble recording system audio from applications like Apple Music or Chrome:")
            print("1. Make sure your virtual audio device is properly installed and configured")
            print("2. Check that your applications are configured to use the system's default output device")
            print("3. For specific applications:")
            print("   - Chrome: Settings > Advanced > System > Use system audio device")
            print("   - Apple Music: Music > Settings > Playback > Output Device")
            print("4. Try setting up a Multi-Output Device in Audio MIDI Setup (Applications > Utilities)")
            print("   to route audio to both your speakers and the virtual device")
            print("5. Refer to the README for detailed setup instructions")

        return False, None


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
