"""
Audio transcription functionality for dictate-to-buffer.

This module provides functions to transcribe audio files to text
using either the OpenAI API with gpt-4o-transcribe model or the local Whisper model.
"""

import os
import threading
from typing import Optional

from openai import OpenAI

# Global variables for transcription configuration
_model = None  # Whisper model instance (loaded on first use)
_model_lock = threading.Lock()  # Thread safety for model loading
_model_name = "base"  # Options: "tiny", "base", "small", "medium", "large"
_use_openai_api = True  # Whether to use OpenAI API or local Whisper model
_openai_client = None  # OpenAI API client (initialized on first use)


def get_openai_client() -> OpenAI:
    """
    Get or initialize the OpenAI client.

    Uses a singleton pattern to avoid creating multiple clients.

    Returns:
        The OpenAI client instance.

    Raises:
        ValueError: If the OPENAI_API_KEY environment variable is not set.
    """
    global _openai_client

    if _openai_client is None:
        # Check if API key is set
        if not os.environ.get("OPENAI_API_KEY"):
            raise ValueError(
                "OPENAI_API_KEY environment variable not set. " "Please set it to use the OpenAI API for transcription."
            )
        _openai_client = OpenAI()

    return _openai_client


def transcribe_with_openai(audio_file: str) -> str:
    """
    Transcribe an audio file to text using the OpenAI API with gpt-4o-transcribe model.

    Args:
        audio_file: Path to the audio file.

    Returns:
        The transcribed text with smart formatting applied.

    Raises:
        FileNotFoundError: If the audio file does not exist.
        ValueError: If the OpenAI API key is not set.
        Exception: For API errors or other issues with transcription.
    """
    if not os.path.exists(audio_file):
        raise FileNotFoundError(f"Audio file not found: {audio_file}")

    client = get_openai_client()

    # Transcribe the audio
    print(f"Transcribing audio file with OpenAI API: {audio_file}")
    with open(audio_file, "rb") as audio:
        result = client.audio.transcriptions.create(model="gpt-4o-transcribe", file=audio)

    # Get the transcribed text
    raw_text: str = result.text

    # Apply smart formatting
    formatted_text: str = format_text(raw_text)

    # Explicitly return a string value
    return formatted_text


def transcribe_audio(audio_file: str, language: Optional[str] = None) -> str:
    """
    Transcribe an audio file to text.

    This function serves as the main entry point for transcription,
    delegating to either OpenAI API or local Whisper model based on configuration.

    Args:
        audio_file: Path to the audio file.
        language: Language code (e.g., "en", "uk"). If None, auto-detect.
                  Note: language is ignored when using OpenAI API.

    Returns:
        The transcribed text with smart formatting applied.

    Raises:
        FileNotFoundError: If the audio file does not exist.
    """
    if not os.path.exists(audio_file):
        raise FileNotFoundError(f"Audio file not found: {audio_file}")

    # Call the transcription function and ensure it returns a string
    result = transcribe_with_openai(audio_file)
    # Force type to be str (this is safe because transcribe_with_openai always returns a string)
    return str(result)


def format_text(text: str) -> str:
    """
    Apply smart formatting to the transcribed text.

    This function improves the raw transcription by:
    - Removing extra whitespace
    - Ensuring proper capitalization at the beginning of sentences
    - Adding proper punctuation at the end if missing

    Args:
        text: The raw transcribed text.

    Returns:
        The formatted text with improved readability.
    """
    if not text:
        return ""

    # Remove extra whitespace
    text = " ".join(text.split())

    # Ensure proper capitalization at the beginning of sentences
    sentences = []
    for sentence in text.split(". "):
        if sentence:
            # Capitalize first letter if the sentence is not empty
            sentence = sentence[0].upper() + sentence[1:] if len(sentence) > 0 else sentence
            sentences.append(sentence)

    text = ". ".join(sentences)

    # Ensure the text ends with proper punctuation
    if text and text[-1] not in [".", "!", "?"]:
        text += "."

    return text
