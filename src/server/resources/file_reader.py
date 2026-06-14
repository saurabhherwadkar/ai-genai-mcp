# =============================================================================
# File Reader Resource Module
# =============================================================================
# This module provides secure file reading capabilities as MCP resources.
# Implements path traversal protection, file size limits, and extension
# filtering. Business logic is in FileReaderService; MCP registration is separate.

import json  # JSON parsing for structured file content
from pathlib import Path  # Object-oriented filesystem path handling

from mcp.server.fastmcp import FastMCP  # MCP server framework

from src.config.config_loader import ResourceConfig  # Resource configuration model
from src.utils.exceptions import (
    ResourceAccessError,  # Resource error exception
    SecurityError,  # Security violation exception
)
from src.utils.logger import get_logger  # Module-level logger factory
from src.utils.validator import InputValidator  # Input validation utility

# Create a logger instance for this module
logger = get_logger(__name__)


class FileReaderService:
    """Provides secure file reading with path validation and size limits."""

    def __init__(
        self,
        base_directory: Path,
        max_file_size: int,
        allowed_extensions: list[str],
    ) -> None:
        """Initialize the file reader with security constraints."""
        # Store the base directory that limits file access scope
        self._base_directory = base_directory.resolve()
        # Store the maximum file size in bytes
        self._max_file_size = max_file_size
        # Store the list of allowed file extensions
        self._allowed_extensions = allowed_extensions
        # Create a validator instance for path checking
        self._validator = InputValidator()
        # Ensure the base directory exists
        self._base_directory.mkdir(parents=True, exist_ok=True)
        # Log the service initialization
        logger.info(
            "FileReaderService initialized: base=%s, max_size=%d",
            str(self._base_directory),
            max_file_size,
        )

    def read_file(self, relative_path: str) -> str:
        """Read a file securely from the configured base directory."""
        # Validate the file path for security threats
        validated_path = self._validator.validate_file_path(
            path=relative_path,
            base_directory=self._base_directory,
            allowed_extensions=self._allowed_extensions,
        )
        # Check that the file actually exists on disk
        if not validated_path.exists():
            # Log the missing file access attempt
            logger.warning("File not found: %s", str(validated_path))
            # Raise a resource access error for the missing file
            raise ResourceAccessError(
                message=f"File not found: {relative_path}",
                resource_uri=f"file://{relative_path}",
            )
        # Check that the path points to a regular file (not directory/symlink)
        if not validated_path.is_file():
            # Log the invalid file type access attempt
            logger.warning("Path is not a regular file: %s", str(validated_path))
            # Raise a resource access error for non-file path
            raise ResourceAccessError(
                message=f"Path is not a regular file: {relative_path}",
                resource_uri=f"file://{relative_path}",
            )
        # Validate the file size against the configured maximum
        self._check_file_size(validated_path)
        try:
            # Read the file content with UTF-8 encoding
            content = validated_path.read_text(encoding="utf-8")
            # Log the successful file read
            logger.info(
                "File read successfully: %s (%d bytes)",
                relative_path,
                len(content),
            )
            # Return the file content
            return content
        except UnicodeDecodeError as error:
            # Log the encoding error
            logger.error("File encoding error: %s", str(error))
            # Raise resource access error for unreadable files
            raise ResourceAccessError(
                message=f"File cannot be read as text: {relative_path}",
                resource_uri=f"file://{relative_path}",
            ) from error
        except PermissionError as error:
            # Log the permission error
            logger.error("File permission denied: %s", str(error))
            # Raise resource access error for permission issues
            raise ResourceAccessError(
                message=f"Permission denied reading file: {relative_path}",
                resource_uri=f"file://{relative_path}",
            ) from error

    def _check_file_size(self, file_path: Path) -> None:
        """Verify the file does not exceed the maximum allowed size."""
        # Get the file size in bytes
        file_size = file_path.stat().st_size
        # Compare against the configured maximum
        if file_size > self._max_file_size:
            # Log the oversized file access attempt
            logger.warning(
                "File too large: %s (%d bytes > %d max)",
                str(file_path),
                file_size,
                self._max_file_size,
            )
            # Raise resource access error for oversized files
            raise ResourceAccessError(
                message=f"File exceeds maximum size ({file_size} > {self._max_file_size} bytes)",
                resource_uri=f"file://{file_path.name}",
            )

    def list_available_files(self) -> list[str]:
        """List all accessible files in the base directory."""
        # Initialize an empty list for available files
        available_files: list[str] = []
        # Check if the base directory exists
        if not self._base_directory.exists():
            # Return empty list if base directory doesn't exist
            return available_files
        # Iterate through all files in the base directory recursively
        for file_path in self._base_directory.rglob("*"):
            # Check if the path is a regular file
            if file_path.is_file():
                # Check if the file extension is in the allowed list
                if file_path.suffix.lower() in self._allowed_extensions:
                    # Calculate the relative path from the base directory
                    relative = file_path.relative_to(self._base_directory)
                    # Add the relative path string to the list
                    available_files.append(str(relative))
        # Sort the file list alphabetically for consistent output
        available_files.sort()
        # Log the number of available files found
        logger.debug("Listed %d available files", len(available_files))
        # Return the sorted list of available files
        return available_files


def register_file_resources(mcp: FastMCP, config: ResourceConfig) -> None:
    """Register file reading resources with the MCP server."""
    # Resolve the base directory path from configuration
    base_dir = Path(config.base_directory).resolve()
    # Create the file reader service with configured constraints
    service = FileReaderService(
        base_directory=base_dir,
        max_file_size=config.max_file_size_bytes,
        allowed_extensions=config.allowed_extensions,
    )
    # Log the resource registration
    logger.info("Registering file reader resources with MCP server")

    @mcp.resource("file://list")
    def list_files() -> str:
        """List all available files that can be read.

        Returns:
            JSON array of available file paths
        """
        # Log the file listing request
        logger.info("File listing resource accessed")
        try:
            # Get the list of available files from the service
            files = service.list_available_files()
            # Return the file list as a JSON array string
            return json.dumps({"available_files": files}, indent=2)
        except Exception as error:
            # Log unexpected errors
            logger.error("Error listing files: %s", str(error))
            # Return error message as JSON
            return json.dumps({"error": str(error)})

    @mcp.resource("file://read/{path}")
    def read_file(path: str) -> str:
        """Read the contents of a file by its relative path.

        Args:
            path: Relative file path within the data directory

        Returns:
            The file contents as a string
        """
        # Log the file read request
        logger.info("File read resource accessed: %s", path)
        try:
            # Read the file through the secure service
            content = service.read_file(path)
            # Return the file content
            return content
        except (ResourceAccessError, SecurityError) as error:
            # Log the access error
            logger.warning("File resource error: %s", str(error))
            # Return error message
            return f"Error: {error.message}"
        except Exception as error:
            # Log unexpected errors
            logger.error("Unexpected file resource error: %s", str(error))
            # Return generic error message
            return f"Error: An unexpected error occurred: {str(error)}"
