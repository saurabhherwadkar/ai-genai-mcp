# =============================================================================
# MCP Client Main Entry Point
# =============================================================================
# This module provides the entry point for the MCP client application.
# It handles argument parsing, configuration loading, and running the
# interactive demo that exercises all server capabilities.

import argparse  # Command-line argument parsing
import asyncio  # Async event loop management
import sys  # System exit functionality
from pathlib import Path  # Object-oriented filesystem path handling

from src.client.interactive_demo import InteractiveDemo  # Demo runner
from src.client.mcp_client import McpClient  # High-level MCP client
from src.config.config_loader import ConfigLoader  # Configuration loader
from src.utils.exceptions import (
    ClientConnectionError,  # Connection error
    ConfigurationError,  # Configuration error
)
from src.utils.logger import (
    configure_logging,  # Logging setup function
    get_logger,  # Module-level logger factory
)

# Create a logger instance for this module
logger = get_logger(__name__)


async def run_demo(config_path: Path | None = None) -> None:
    """Run the interactive MCP client demonstration."""
    # Load the application configuration
    config = ConfigLoader(config_path=config_path)
    # Configure logging with loaded settings
    configure_logging(config.logging)
    # Log the client startup
    logger.info("Starting MCP client demo")
    # Create the MCP client with loaded configuration
    client = McpClient(config=config.client)
    # Connect to the server and run the demo
    async with await client.connect() as connected_client:
        # Create the interactive demo instance
        demo = InteractiveDemo(connected_client)
        # Run the full demonstration
        await demo.run()
    # Log the client shutdown
    logger.info("MCP client demo completed")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments for the client."""
    # Create the argument parser with a description
    parser = argparse.ArgumentParser(
        description="MCP Python Client - Interactive Demo and Tool Runner",
    )
    # Add the configuration file path argument
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to the configuration file (default: config/settings.yaml)",
    )
    # Parse and return the arguments
    return parser.parse_args()


def main() -> None:
    """Main entry point for the MCP client application."""
    try:
        # Parse command-line arguments
        args = parse_arguments()
        # Determine the configuration file path
        config_path = Path(args.config) if args.config else None
        # Run the async demo using asyncio
        asyncio.run(run_demo(config_path=config_path))
    except ConfigurationError as error:
        # Print configuration error and exit
        print(f"Configuration error: {error.message}", file=sys.stderr)
        # Exit with error code
        sys.exit(1)
    except ClientConnectionError as error:
        # Print connection error and exit
        print(f"Connection error: {error.message}", file=sys.stderr)
        # Exit with error code
        sys.exit(1)
    except KeyboardInterrupt:
        # Handle graceful shutdown on Ctrl+C
        print("\nClient interrupted by user")
        # Exit cleanly
        sys.exit(0)
    except Exception as error:
        # Print unexpected errors
        print(f"Unexpected error: {error}", file=sys.stderr)
        # Exit with error code
        sys.exit(1)


# Script entry point guard
if __name__ == "__main__":
    # Call the main function when run directly
    main()
