"""
Refactored main module following SOLID principles.

This module serves as the application entry point and follows the
Single Responsibility Principle by only handling application bootstrapping.
"""

import sys
from typing import Optional

from .infrastructure.cli import CLIInterface
from .infrastructure.config import ConfigFactory, ConfigurationManager
from .infrastructure.container import ContainerFactory


class Application:
    """
    Main application class.

    Follows Single Responsibility Principle - only responsible for application flow.
    Follows Dependency Inversion - depends on abstractions through dependency injection.
    """

    def __init__(self) -> None:
        """Initialize application with dependencies."""
        self._cli = CLIInterface()
        self._config_manager = ConfigurationManager()
        self._container = ContainerFactory.create_container(self._config_manager)

    def run(self, args: Optional[list] = None) -> int:
        """
        Run the application.

        Returns:
            Exit code (0 for success, 1 for error)
        """
        try:
            # Parse command-line arguments
            parsed_args = self._cli.parse_arguments(args)

            # Handle special commands that don't require full setup
            system_info_service = self._container.get_system_info_service(parsed_args.verbose)
            if self._cli.handle_special_commands(parsed_args, system_info_service):
                return 0

            # Check if video processing mode
            if parsed_args.video:
                return self._run_video_mode(parsed_args)

            # Otherwise run standard dictation mode
            return self._run_dictation_mode(parsed_args)

        except Exception as e:
            self._cli.handle_error(e, getattr(parsed_args, "verbose", False) if "parsed_args" in locals() else False)
            return 1

    def _run_dictation_mode(self, parsed_args) -> int:
        """Run standard voice dictation mode."""
        # Validate configuration
        self._config_manager.validate_configuration()

        # Display verbose configuration if requested
        self._cli.display_verbose_config(parsed_args)

        # Create dictation configuration from CLI args
        dictation_config = ConfigFactory.from_cli_args(parsed_args)

        # Get orchestrator and execute dictation workflow
        orchestrator = self._container.get_orchestrator(parsed_args.verbose)
        success = orchestrator.execute_dictation(dictation_config)

        return 0 if success else 1

    def _run_video_mode(self, parsed_args) -> int:
        """Run video transcription mode."""
        from .core.models import AudioQuality, VideoProcessingRequest

        # Validate configuration
        self._config_manager.validate_configuration()

        if parsed_args.verbose:
            print(f"Starting video transcription: {parsed_args.video}")
            if parsed_args.output:
                print(f"Output file: {parsed_args.output}")

        # Create video processing request
        audio_quality = AudioQuality(parsed_args.quality) if hasattr(parsed_args, "quality") else AudioQuality.MEDIUM
        request = VideoProcessingRequest(
            video_file=parsed_args.video,
            output_file=parsed_args.output,
            audio_quality=audio_quality,
        )

        # Get video orchestrator and process video
        video_orchestrator = self._container.get_video_orchestrator(parsed_args.verbose)
        result = video_orchestrator.process_video(request)

        if result.success:
            print(f"✓ Transcription saved to: {result.output_file}")
            return 0
        else:
            print(f"✗ Video processing failed: {result.error_message}")
            return 1


def main() -> None:
    """Entry point for the application."""
    app = Application()
    exit_code = app.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
