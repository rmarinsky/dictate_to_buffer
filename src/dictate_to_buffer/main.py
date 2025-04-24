"""
Dictate to Buffer main module.

This script provides the main functionality for recording audio from the microphone,
transcribing it using the OpenAI API, and copying/pasting the results.
"""

import os
import sys
import tempfile
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Add the parent directory to sys.path to handle running as script
parent_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(parent_dir))

# Import application modules with fallbacks for different running contexts
try:
    # Try package imports first (when installed or running from parent directory)
    import dictate_to_buffer.audio as audio
    import dictate_to_buffer.transcribe as transcribe
    from dictate_to_buffer.clipboard import copy_to_clipboard
except ImportError:
    try:
        # When run as a module
        from . import audio, transcribe
        from .clipboard import copy_to_clipboard
    except ImportError:
        # Fallback to local imports when run directly from this directory
        import audio as audio_local
        import transcribe as transcribe_local
        from clipboard import copy_to_clipboard as copy_to_clipboard_local

        # Assign to the expected variable names
        audio = audio_local
        transcribe = transcribe_local
        copy_to_clipboard = copy_to_clipboard_local


def main() -> None:
    """Main entry point for the application.

    This function handles the full pipeline of recording audio, transcribing it,
    and handling the clipboard operations based on which key was pressed.
    """
    # Load environment variables from .env file
    load_dotenv()

    # Create a temporary file for the audio recording
    audio_file = create_temp_audio_file()

    try:
        # Record and process audio
        if not record_and_process_audio(audio_file):
            return
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Clean up temporary file
        cleanup_temp_file(audio_file)


def create_temp_audio_file() -> str:
    """Create a temporary WAV file for audio recording.

    Returns:
        str: Path to the temporary file
    """
    temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    temp_file.close()
    return temp_file.name


def record_and_process_audio(audio_file: str) -> bool:
    """Record audio and process the transcription.

    Args:
        audio_file (str): Path to the temporary audio file

    Returns:
        bool: True if the processing was successful, False otherwise
    """
    # Record audio (can be interrupted with keys)
    success, stop_key = audio.record_audio(audio_file, max_duration=60)

    if not success:
        print("Error recording audio.")
        return False

    print("Recording complete.")

    # Transcribe the audio
    print("Transcribing audio with OpenAI API...")
    transcribed_text = transcribe.transcribe_audio(audio_file)

    # Handle clipboard operations based on stop key
    handle_clipboard_operations(transcribed_text, stop_key)

    return True


def handle_clipboard_operations(text: str, stop_key: Optional[str]) -> None:
    """Handle clipboard operations based on which key was used to stop recording.

    Args:
        text (str): The transcribed text
        stop_key (str): The key used to stop recording
    """
    # Determine if we should auto-paste based on the stop key
    auto_paste = stop_key in ["esc", "enter"] if stop_key else False

    if auto_paste:
        print(f"Auto-pasting because you pressed {stop_key}...")
    else:
        print(f"Only copying to clipboard because you pressed {stop_key}...")

    copy_to_clipboard(text, auto_paste=auto_paste)


def cleanup_temp_file(file_path: str) -> None:
    """Clean up the temporary audio file.

    Args:
        file_path (str): Path to the temporary file
    """
    if os.path.exists(file_path):
        os.unlink(file_path)
        # print(f"Temporary file {file_path} removed")


if __name__ == "__main__":
    main()
