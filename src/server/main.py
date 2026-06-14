# =============================================================================
# MCP Server Main Entry Point
# =============================================================================
# This module creates and configures the MCP server with all tools,
# resources, and prompts registered. It handles server lifecycle
# including initialization, configuration loading, and startup.

import argparse  # Command-line argument parsing
import sys  # System exit and path manipulation
from pathlib import Path  # Object-oriented filesystem path handling

from mcp.server.fastmcp import FastMCP  # MCP server framework

from src.config.config_loader import ConfigLoader  # Configuration loader
from src.server.prompts.code_review import register_code_review_prompts  # Code review prompts
from src.server.prompts.summarization import register_summarization_prompts  # Summarization prompts
from src.server.resources.file_reader import register_file_resources  # File reader resources
from src.server.resources.system_info import register_system_resources  # System info resources
from src.server.tools.calculator import register_calculator_tools  # Calculator tools
from src.server.tools.string_utils import register_string_tools  # String utility tools
from src.server.tools.weather import register_weather_tools  # Weather tools
from src.utils.exceptions import ConfigurationError  # Configuration error type
from src.utils.logger import (
    configure_logging,  # Logging setup function
    get_logger,  # Module-level logger factory
)

# Create a logger instance for this module
logger = get_logger(__name__)


def create_mcp_server(config_path: Path | None = None) -> FastMCP:
    """Create and configure the MCP server with all components registered."""
    # Load the application configuration from the settings file
    config = _load_configuration(config_path)
    # Configure the logging system with loaded settings
    configure_logging(config.logging)
    # Log the server creation start
    logger.info("Creating MCP server: %s v%s", config.server.name, config.server.version)
    # Create the FastMCP server instance with configured name
    mcp = FastMCP(config.server.name)
    # Register all tool handlers with the server
    _register_tools(mcp, config)
    # Register all resource handlers with the server
    _register_resources(mcp, config)
    # Register all prompt handlers with the server
    _register_prompts(mcp)
    # Log successful server creation
    logger.info("MCP server created successfully with all components registered")
    # Return the configured server instance
    return mcp


def _load_configuration(config_path: Path | None) -> ConfigLoader:
    """Load and validate the application configuration."""
    try:
        # Create the configuration loader with the specified path
        config = ConfigLoader(config_path=config_path)
        # Log successful configuration loading
        logger.info("Configuration loaded successfully")
        # Return the loaded configuration
        return config
    except ConfigurationError as error:
        # Log the configuration error
        logger.error("Failed to load configuration: %s", str(error))
        # Re-raise the configuration error
        raise


def _register_tools(mcp: FastMCP, config: ConfigLoader) -> None:
    """Register all tool handlers with the MCP server."""
    # Log the start of tool registration
    logger.info("Registering tools with MCP server")
    # Register calculator mathematical tools
    register_calculator_tools(mcp, config.tools)
    # Register string manipulation tools
    register_string_tools(mcp, config.tools)
    # Register weather information tools
    register_weather_tools(mcp, config.tools)
    # Log successful tool registration
    logger.info("All tools registered successfully")


def _register_resources(mcp: FastMCP, config: ConfigLoader) -> None:
    """Register all resource handlers with the MCP server."""
    # Log the start of resource registration
    logger.info("Registering resources with MCP server")
    # Register file reading resources with security constraints
    register_file_resources(mcp, config.resources)
    # Register system information resources
    register_system_resources(mcp)
    # Log successful resource registration
    logger.info("All resources registered successfully")


def _register_prompts(mcp: FastMCP) -> None:
    """Register all prompt templates with the MCP server."""
    # Log the start of prompt registration
    logger.info("Registering prompts with MCP server")
    # Register code review prompt templates
    register_code_review_prompts(mcp)
    # Register text summarization prompt templates
    register_summarization_prompts(mcp)
    # Log successful prompt registration
    logger.info("All prompts registered successfully")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments for the server."""
    # Create the argument parser with a description
    parser = argparse.ArgumentParser(
        description="MCP Python Server - Model Context Protocol Server Implementation",
    )
    # Add the configuration file path argument
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to the configuration file (default: config/settings.yaml)",
    )
    # Add the transport type argument
    parser.add_argument(
        "--transport",
        type=str,
        choices=["stdio", "sse"],
        default=None,
        help="Transport type to use (default: from config file)",
    )
    # Parse and return the arguments
    return parser.parse_args()


def main() -> None:
    """Main entry point for the MCP server application."""
    try:
        # Parse command-line arguments
        args = parse_arguments()
        # Determine the configuration file path
        config_path = Path(args.config) if args.config else None
        # Create the configured MCP server
        mcp = create_mcp_server(config_path=config_path)
        # Log the server startup
        logger.info("Starting MCP server...")
        # Run the server with the configured transport
        mcp.run()
    except ConfigurationError as error:
        # Print configuration error and exit
        print(f"Configuration error: {error.message}", file=sys.stderr)
        # Exit with error code
        sys.exit(1)
    except KeyboardInterrupt:
        # Handle graceful shutdown on Ctrl+C
        logger.info("Server shutdown requested by user")
        # Exit cleanly
        sys.exit(0)
    except Exception as error:
        # Log unexpected fatal errors
        logger.critical("Fatal server error: %s", str(error))
        # Print error to stderr
        print(f"Fatal error: {error}", file=sys.stderr)
        # Exit with error code
        sys.exit(1)


# Script entry point guard
if __name__ == "__main__":
    # Call the main function when run directly
    main()
