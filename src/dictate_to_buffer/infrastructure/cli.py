"""Command-line interface implementation."""

import argparse
from typing import Optional

from ..core.exceptions import ConfigurationError, DictationError
from ..services.system_info_service import SystemInfoService


class CLIInterface:
    """
    Command-line interface handler.

    Follows Single Responsibility Principle - only handles CLI parsing and display.
    """

    def __init__(self) -> None:
        """Initialize CLI interface."""
        self._parser = self._create_argument_parser()

    def parse_arguments(self, args: Optional[list[str]] = None) -> argparse.Namespace:
        """Parse command-line arguments."""
        return self._parser.parse_args(args)

    def handle_special_commands(self, args: argparse.Namespace, system_info_service: SystemInfoService) -> bool:
        """
        Handle special commands that don't run the main workflow.

        Returns:
            True if a special command was handled, False otherwise
        """
        if args.info:
            system_info_service.display_system_info()
            return True

        return False

    def display_verbose_config(self, args: argparse.Namespace) -> None:
        """Display configuration in verbose mode."""
        if args.verbose:
            print("Starting dictate-to-buffer with the following settings:")
            print(f"  Quality: {args.quality}")
            print(f"  Duration: {args.duration} seconds")
            print(f"  Optimization: {'disabled' if args.no_optimize else 'enabled'}")
            print(f"  Auto-paste: {'disabled' if args.no_paste else 'enabled'}")
            print()

    def handle_error(self, error: Exception, verbose: bool = False) -> None:
        """Handle and display errors appropriately."""
        if isinstance(error, KeyboardInterrupt):
            print("\nOperation cancelled by user.")
        elif isinstance(error, (ConfigurationError, DictationError)):
            print(f"Error: {error}")
        else:
            if verbose:
                import traceback

                traceback.print_exc()
            else:
                print(f"Error: {error}")

    def _create_argument_parser(self) -> argparse.ArgumentParser:
        """Create and configure the command-line argument parser."""
        parser = argparse.ArgumentParser(
            prog="dictate",
            description="Dictate to Buffer - Voice dictation and video transcription with AI for macOS",
            epilog="""
Examples:
  # Voice dictation mode
  dictate                          # Start recording with default settings
  dictate --quality high          # Use high-quality audio recording
  dictate --duration 30           # Record for maximum 30 seconds
  dictate --no-optimize           # Skip audio optimization
  dictate --no-paste              # Only copy to clipboard, never auto-paste

  # Video transcription mode
  dictate --video video.mp4       # Transcribe video and save to markdown
  dictate --video meeting.mov --output notes.md  # Custom output file
            """,
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )

        # Audio quality options
        parser.add_argument(
            "--quality",
            choices=["high", "medium", "low"],
            default="medium",
            help="Audio quality preset (default: medium). "
            "High: 22kHz/64kbps, Medium: 16kHz/32kbps, Low: 12kHz/24kbps",
        )

        # Recording duration
        parser.add_argument(
            "--duration",
            "-d",
            type=int,
            default=60,
            metavar="SECONDS",
            help="Maximum recording duration in seconds (default: 60)",
        )

        # Audio optimization
        parser.add_argument(
            "--no-optimize",
            action="store_true",
            help="Skip audio compression optimization (keeps larger WAV files)",
        )

        # Auto-paste behavior
        parser.add_argument(
            "--no-paste",
            action="store_true",
            help="Never auto-paste transcribed text (only copy to clipboard)",
        )

        # Show version
        parser.add_argument(
            "--version",
            action="version",
            version="%(prog)s 0.1.0",
            help="Show version information and exit",
        )

        # Verbose output
        parser.add_argument(
            "--verbose",
            "-v",
            action="store_true",
            help="Enable verbose output for debugging",
        )

        # Show system information
        parser.add_argument(
            "--info",
            action="store_true",
            help="Show system information and requirements, then exit",
        )

        # Video processing mode
        parser.add_argument(
            "--video",
            type=str,
            metavar="VIDEO_FILE",
            help="Process video file and transcribe audio (saves to markdown file)",
        )

        # Output file for video transcription
        parser.add_argument(
            "--output",
            "-o",
            type=str,
            metavar="OUTPUT_FILE",
            help="Output markdown file for video transcription (default: auto-generated)",
        )

        return parser
