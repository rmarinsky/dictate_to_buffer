"""Clipboard service implementation."""

import time

import pyperclip
from pynput.keyboard import Controller, Key

from ..core.interfaces import ClipboardServiceInterface, LoggerInterface
from ..core.models import ClipboardRequest


class SystemClipboardService(ClipboardServiceInterface):
    """
    System clipboard service implementation.

    Follows Single Responsibility Principle - only handles clipboard operations.
    """

    def __init__(self, logger: LoggerInterface) -> None:
        """Initialize clipboard service."""
        self._logger = logger
        self._keyboard = Controller()

    def copy_and_paste(self, request: ClipboardRequest) -> bool:
        """Copy text to clipboard and optionally paste it."""
        try:
            if not request.text:
                self._logger.warning("Attempting to copy empty text")
                return False

            # Copy to clipboard
            pyperclip.copy(request.text)

            # Show preview
            preview = request.text[:50] + ("..." if len(request.text) > 50 else "")
            self._logger.info(f"Copied to clipboard: {preview}")

            # Auto-paste if requested
            if request.auto_paste:
                return self._paste_from_clipboard()

            return True

        except Exception as e:
            self._logger.error(f"Clipboard operation failed: {e}", e)
            return False

    def get_content(self) -> str:
        """Get current clipboard content."""
        try:
            return pyperclip.paste()
        except Exception as e:
            self._logger.error(f"Failed to get clipboard content: {e}", e)
            return ""

    def _paste_from_clipboard(self) -> bool:
        """Simulate keyboard paste operation (Cmd+V)."""
        try:
            # Small delay to ensure clipboard is updated
            time.sleep(0.2)

            # Simulate Cmd+V (paste)
            self._keyboard.press(Key.cmd)
            self._keyboard.press("v")
            self._keyboard.release("v")
            self._keyboard.release(Key.cmd)

            self._logger.info("Auto-pasted clipboard contents")
            return True

        except Exception as e:
            self._logger.error(f"Auto-paste failed: {e}", e)
            return False
