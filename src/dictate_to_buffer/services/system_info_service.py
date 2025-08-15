"""System information service."""

import os
import platform
import subprocess
import sys

from ..core.interfaces import LoggerInterface


class SystemInfoService:
    """
    System information service.

    Follows Single Responsibility Principle - only handles system information.
    """

    def __init__(self, logger: LoggerInterface) -> None:
        """Initialize system info service."""
        self._logger = logger

    def display_system_info(self) -> None:
        """Display comprehensive system information."""
        print("=== Dictate to Buffer - System Information ===\n")

        # Python and OS info
        print(f"Python version: {sys.version}")
        print(f"Operating system: {platform.system()} {platform.version()}")

        if platform.system() != "Darwin":
            print("⚠️  Warning: This application is designed for macOS")

        # API key status
        self._display_api_key_status()

        # FFmpeg availability
        self._display_ffmpeg_status()

        # Dependencies
        self._display_dependencies_status()

        # macOS permissions
        self._display_permissions_info()

    def _display_api_key_status(self) -> None:
        """Display OpenAI API key status."""
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            print("✅ OpenAI API key: Found")
        else:
            print("❌ OpenAI API key: Not found in environment")
            print("   Set with: export OPENAI_API_KEY='your-key-here'")

    def _display_ffmpeg_status(self) -> None:
        """Display FFmpeg availability status."""
        try:
            subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=5)
            print("✅ ffmpeg: Available (audio optimization enabled)")
        except (subprocess.SubprocessError, FileNotFoundError, subprocess.TimeoutExpired):
            print("⚠️  ffmpeg: Not available (audio optimization disabled)")
            print("   Install with: brew install ffmpeg")

    def _display_dependencies_status(self) -> None:
        """Display status of all dependencies."""
        print("\n=== Required Dependencies ===")

        dependencies = self._get_dependencies_list()

        for package, description in dependencies:
            try:
                import_name = self._get_import_name(package)
                __import__(import_name)
                print(f"✅ {package}: Available - {description}")
            except ImportError:
                print(f"❌ {package}: Missing - {description}")

    def _display_permissions_info(self) -> None:
        """Display macOS permissions information."""
        print("\n=== macOS Permissions Required ===")
        print("🎤 Microphone access: Required for audio recording")
        print("🖱️  Accessibility access: Required for keyboard monitoring and auto-paste")
        print("   Enable in: System Preferences > Privacy & Security")

    def _get_dependencies_list(self) -> list[tuple[str, str]]:
        """Get list of dependencies with descriptions."""
        return [
            ("openai", "OpenAI API client"),
            ("sounddevice", "Audio recording"),
            ("scipy", "Audio file operations"),
            ("numpy", "Numerical operations"),
            ("pynput", "Keyboard monitoring & auto-paste"),
            ("pyperclip", "Clipboard operations"),
            ("python-dotenv", "Environment variable loading"),
        ]

    def _get_import_name(self, package: str) -> str:
        """Get the import name for a package."""
        # Handle special cases
        if package == "python-dotenv":
            return "dotenv"
        return package.replace("-", "_")
