"""
Clipboard functionality for dictate-to-buffer.

This module provides functions to copy text to the clipboard
and optionally paste it at the current cursor position.
"""

import time

import pyperclip
from pynput.keyboard import Controller, Key

# Initialize keyboard controller as a module-level singleton
_keyboard = Controller()


def copy_to_clipboard(text: str, auto_paste: bool = False) -> None:
    """
    Copy text to the clipboard and optionally paste it.

    Args:
        text: The text to copy to the clipboard.
        auto_paste: Whether to automatically paste the text after copying.
    """
    if not text:
        print("Warning: Attempting to copy empty text to clipboard")
        return

    # Copy text to system clipboard
    pyperclip.copy(text)

    # Show a preview of the copied text
    preview = text[:50] + ("..." if len(text) > 50 else "")
    print(f"Copied to clipboard: {preview}")

    # Automatically paste if requested
    if auto_paste:
        paste_from_clipboard()


def paste_from_clipboard() -> None:
    """
    Simulate keyboard paste operation (Cmd+V) to paste clipboard contents.

    This function simulates pressing Cmd+V to paste the clipboard contents
    at the current cursor position.
    """
    # Small delay to ensure the clipboard has been updated
    time.sleep(0.2)

    try:
        # Simulate Cmd+V (paste)
        _keyboard.press(Key.cmd)
        _keyboard.press("v")
        _keyboard.release("v")
        _keyboard.release(Key.cmd)

        print("Pasted clipboard contents")
    except Exception as e:
        print(f"Error pasting clipboard contents: {e}")


def get_clipboard_content() -> str:
    """
    Get the current clipboard content.

    Returns:
        The current clipboard content as a string.
    """
    try:
        return pyperclip.paste()
    except Exception as e:
        print(f"Error getting clipboard content: {e}")
        return ""
