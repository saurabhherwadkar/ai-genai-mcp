# =============================================================================
# Logging Configuration Module
# =============================================================================
# This module sets up application-wide logging with configurable levels,
# rotating file handlers, and console output. Log levels are controlled
# through the settings.yaml configuration file.

import logging  # Python standard logging framework
import sys  # System-specific parameters for console output
from logging.handlers import RotatingFileHandler  # Log rotation handler
from pathlib import Path  # Object-oriented filesystem path handling

from src.config.config_loader import LoggingConfig  # Logging configuration model

# =============================================================================
# Sensitive Data Patterns for Log Sanitization
# =============================================================================
# List of patterns that should be redacted from log output
SENSITIVE_PATTERNS: list[str] = [
    "password",  # Password fields
    "api_key",  # API key values
    "secret",  # Secret tokens
    "token",  # Authentication tokens
    "authorization",  # Authorization headers
]


class SanitizingFormatter(logging.Formatter):
    """Custom log formatter that redacts sensitive information."""

    def __init__(self, fmt: str | None = None, datefmt: str | None = None) -> None:
        """Initialize the sanitizing formatter with format strings."""
        # Call parent constructor with the provided format strings
        super().__init__(fmt=fmt, datefmt=datefmt)

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record while redacting sensitive data."""
        # Get the formatted message from the parent formatter
        formatted_message = super().format(record)
        # Apply sanitization to remove sensitive values
        sanitized_message = self._sanitize(formatted_message)
        # Return the sanitized log message
        return sanitized_message

    def _sanitize(self, message: str) -> str:
        """Remove sensitive data patterns from the log message."""
        # Start with the original message
        result = message
        # Check each sensitive pattern against the message
        for pattern in SENSITIVE_PATTERNS:
            # Convert message to lowercase for case-insensitive matching
            lower_message = result.lower()
            # Find occurrences of the pattern in the message
            index = lower_message.find(pattern)
            # Process all occurrences of this pattern
            while index != -1:
                # Find the value portion after the pattern and separator
                value_start = result.find("=", index)
                # Check if there is an assignment operator
                if value_start == -1:
                    # Try colon separator instead
                    value_start = result.find(":", index)
                # If a separator was found, redact the value after it
                if value_start != -1 and value_start < index + len(pattern) + 3:
                    # Find the end of the value (next space or end of string)
                    value_end = result.find(" ", value_start + 1)
                    # If no space found, value extends to end of string
                    if value_end == -1:
                        # Set end to the length of the message
                        value_end = len(result)
                    # Replace the value with a redacted placeholder
                    result = result[:value_start + 1] + " [REDACTED]" + result[value_end:]
                # Search for the next occurrence after current position
                index = lower_message.find(pattern, index + len(pattern))
                # Update the lowercase version for next iteration
                lower_message = result.lower()
        # Return the sanitized result
        return result


def configure_logging(config: LoggingConfig) -> None:
    """Configure the application-wide logging system."""
    # Get the root logger instance
    root_logger = logging.getLogger()
    # Set the root logger level from configuration
    root_logger.setLevel(getattr(logging, config.level.upper(), logging.INFO))
    # Clear any existing handlers to prevent duplicate output
    root_logger.handlers.clear()
    # Create the sanitizing formatter with configured patterns
    formatter = SanitizingFormatter(fmt=config.format, datefmt=config.date_format)
    # Set up file-based logging with rotation
    _setup_file_handler(root_logger, config, formatter)
    # Set up console logging if enabled in configuration
    if config.console_output:
        # Add console handler for terminal output
        _setup_console_handler(root_logger, config, formatter)


def _setup_file_handler(
    logger: logging.Logger,
    config: LoggingConfig,
    formatter: SanitizingFormatter,
) -> None:
    """Set up the rotating file handler for persistent log storage."""
    # Resolve the log file path relative to the project root
    log_file_path = Path(config.file_path)
    # Create the log directory if it does not exist
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    # Create the rotating file handler with size-based rotation
    file_handler = RotatingFileHandler(
        filename=str(log_file_path),  # Path to the log file
        maxBytes=config.max_file_size_bytes,  # Maximum file size before rotation
        backupCount=config.backup_count,  # Number of backup files to keep
        encoding="utf-8",  # Use UTF-8 encoding for log files
    )
    # Set the handler's log level to match the root logger
    file_handler.setLevel(getattr(logging, config.level.upper(), logging.INFO))
    # Apply the sanitizing formatter to the file handler
    file_handler.setFormatter(formatter)
    # Add the file handler to the logger
    logger.addHandler(file_handler)


def _setup_console_handler(
    logger: logging.Logger,
    config: LoggingConfig,
    formatter: SanitizingFormatter,
) -> None:
    """Set up the console handler for terminal log output."""
    # Create a stream handler that outputs to stderr
    console_handler = logging.StreamHandler(stream=sys.stderr)
    # Set the console handler's log level from configuration
    console_handler.setLevel(getattr(logging, config.level.upper(), logging.INFO))
    # Apply the sanitizing formatter to the console handler
    console_handler.setFormatter(formatter)
    # Add the console handler to the logger
    logger.addHandler(console_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a named logger instance for a specific module."""
    # Create and return a child logger with the given name
    return logging.getLogger(name)
