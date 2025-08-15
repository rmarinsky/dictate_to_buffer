"""Transcription service implementation."""

import os
from typing import Optional

from openai import OpenAI

from ..core.exceptions import ConfigurationError, TranscriptionError
from ..core.interfaces import LoggerInterface, TranscriptionServiceInterface
from ..core.models import TranscriptionRequest, TranscriptionResult


class OpenAITranscriptionService(TranscriptionServiceInterface):
    """
    OpenAI-based transcription service.

    Follows Single Responsibility Principle - only handles transcription.
    Follows Dependency Inversion - depends on logger abstraction.
    """

    def __init__(self, logger: LoggerInterface, api_key: Optional[str] = None) -> None:
        """Initialize transcription service."""
        self._logger = logger
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self._client: Optional[OpenAI] = None

    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        """Transcribe audio to text using OpenAI API."""
        try:
            if not self.is_available():
                raise TranscriptionError("OpenAI transcription service is not available")

            client = self._get_client()

            self._logger.debug(f"Transcribing audio file: {request.audio_file}")

            with open(request.audio_file, "rb") as audio_file:
                result = client.audio.transcriptions.create(
                    model="gpt-4o-transcribe",
                    file=audio_file,
                    language=request.language,
                )

            raw_text = result.text
            formatted_text = self._format_text(raw_text)

            self._logger.debug(f"Transcription completed: {len(formatted_text)} characters")

            return TranscriptionResult(
                success=True,
                text=formatted_text,
            )

        except FileNotFoundError:
            error_msg = f"Audio file not found: {request.audio_file}"
            self._logger.error(error_msg)
            return TranscriptionResult(success=False, error_message=error_msg)

        except Exception as e:
            error_msg = f"Transcription failed: {e}"
            self._logger.error(error_msg, e)
            return TranscriptionResult(success=False, error_message=error_msg)

    def is_available(self) -> bool:
        """Check if transcription service is available."""
        return self._api_key is not None

    def _get_client(self) -> OpenAI:
        """Get or create OpenAI client."""
        if self._client is None:
            if not self._api_key:
                raise ConfigurationError("OpenAI API key not provided")
            self._client = OpenAI(api_key=self._api_key)
        return self._client

    def _format_text(self, text: str) -> str:
        """Apply smart formatting to transcribed text."""
        if not text:
            return ""

        # Remove extra whitespace
        text = " ".join(text.split())

        # Capitalize sentences
        sentences = []
        for sentence in text.split(". "):
            if sentence:
                sentence = sentence[0].upper() + sentence[1:] if len(sentence) > 0 else sentence
                sentences.append(sentence)

        text = ". ".join(sentences)

        # Ensure proper punctuation at the end
        if text and text[-1] not in [".", "!", "?"]:
            text += "."

        return text
