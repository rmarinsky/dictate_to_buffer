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

        except Exception as e:
            self._cli.handle_error(e, getattr(parsed_args, "verbose", False) if "parsed_args" in locals() else False)
            return 1


def main() -> None:
    """Entry point for the application."""
    app = Application()
    exit_code = app.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
