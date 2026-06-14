# =============================================================================
# Unit Tests for Logger Module
# =============================================================================
# Tests logging configuration, log level setting, file handler creation,
# console handler creation, and sensitive data sanitization.

import logging  # Python logging framework
from pathlib import Path  # Path handling

from src.config.config_loader import LoggingConfig  # Logging configuration model
from src.utils.logger import (
    SanitizingFormatter,  # Custom formatter
    configure_logging,  # Logging setup function
    get_logger,  # Logger factory function
)


class TestConfigureLogging:
    """Test the configure_logging function."""

    def test_sets_log_level(self, logging_config: LoggingConfig) -> None:
        """Test that configure_logging sets the correct log level."""
        # Configure logging with the test config
        configure_logging(logging_config)
        # Get the root logger
        root_logger = logging.getLogger()
        # Verify the level is set to DEBUG
        assert root_logger.level == logging.DEBUG

    def test_creates_file_handler(self, logging_config: LoggingConfig) -> None:
        """Test that a file handler is created."""
        # Configure logging
        configure_logging(logging_config)
        # Get the root logger
        root_logger = logging.getLogger()
        # Check that at least one handler exists
        assert len(root_logger.handlers) >= 1

    def test_creates_log_directory(self, logging_config: LoggingConfig) -> None:
        """Test that the log directory is created if missing."""
        # Configure logging (should create the logs directory)
        configure_logging(logging_config)
        # Verify the log directory was created
        log_dir = Path(logging_config.file_path).parent
        # Check the directory exists
        assert log_dir.exists()

    def test_no_console_handler_when_disabled(self, tmp_path: Path) -> None:
        """Test that console handler is not added when disabled."""
        # Create config with console output disabled
        config = LoggingConfig(
            level="INFO",
            file_path=str(tmp_path / "logs" / "test.log"),
            console_output=False,
        )
        # Configure logging
        configure_logging(config)
        # Get the root logger
        root_logger = logging.getLogger()
        # Count stream handlers
        stream_handlers = [
            h for h in root_logger.handlers
            if isinstance(h, logging.StreamHandler) and not hasattr(h, "baseFilename")
        ]
        # Verify no console stream handlers exist
        assert len(stream_handlers) == 0

    def test_clears_existing_handlers(self, logging_config: LoggingConfig) -> None:
        """Test that existing handlers are cleared on reconfigure."""
        # Configure logging first time
        configure_logging(logging_config)
        # Get handler count
        root_logger = logging.getLogger()
        # Record initial handler count
        first_count = len(root_logger.handlers)
        # Configure logging again
        configure_logging(logging_config)
        # Verify handlers were cleared and recreated (same count)
        assert len(root_logger.handlers) == first_count


class TestGetLogger:
    """Test the get_logger function."""

    def test_returns_named_logger(self) -> None:
        """Test that get_logger returns a logger with the given name."""
        # Get a named logger
        logger = get_logger("test.module")
        # Verify the logger name
        assert logger.name == "test.module"

    def test_returns_logger_instance(self) -> None:
        """Test that get_logger returns a Logger instance."""
        # Get a logger
        logger = get_logger("another.module")
        # Verify the type
        assert isinstance(logger, logging.Logger)

    def test_same_name_returns_same_logger(self) -> None:
        """Test that the same name returns the same logger instance."""
        # Get two loggers with the same name
        logger1 = get_logger("shared.name")
        # Get another with the same name
        logger2 = get_logger("shared.name")
        # Verify they are the same instance
        assert logger1 is logger2


class TestSanitizingFormatter:
    """Test the SanitizingFormatter class."""

    def test_normal_message_unchanged(self) -> None:
        """Test that normal messages pass through unchanged."""
        # Create a formatter
        formatter = SanitizingFormatter(fmt="%(message)s")
        # Create a log record with a normal message
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Normal log message",
            args=None,
            exc_info=None,
        )
        # Format the record
        result = formatter.format(record)
        # Verify the message is unchanged
        assert result == "Normal log message"

    def test_sanitizes_password(self) -> None:
        """Test that password values are redacted."""
        # Create a formatter
        formatter = SanitizingFormatter(fmt="%(message)s")
        # Create a record with a password
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="User login password=secret123 completed",
            args=None,
            exc_info=None,
        )
        # Format the record
        result = formatter.format(record)
        # Verify the password value is redacted
        assert "secret123" not in result
        # Verify REDACTED placeholder is present
        assert "[REDACTED]" in result

    def test_sanitizes_api_key(self) -> None:
        """Test that API key values are redacted."""
        # Create a formatter
        formatter = SanitizingFormatter(fmt="%(message)s")
        # Create a record with an API key
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Request with api_key=abc123def456",
            args=None,
            exc_info=None,
        )
        # Format the record
        result = formatter.format(record)
        # Verify the API key is redacted
        assert "abc123def456" not in result

    def test_sanitizes_token(self) -> None:
        """Test that token values are redacted."""
        # Create a formatter
        formatter = SanitizingFormatter(fmt="%(message)s")
        # Create a record with a token
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Auth token=bearer_xyz789",
            args=None,
            exc_info=None,
        )
        # Format the record
        result = formatter.format(record)
        # Verify the token is redacted
        assert "bearer_xyz789" not in result
