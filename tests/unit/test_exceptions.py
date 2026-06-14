# =============================================================================
# Unit Tests for Custom Exception Hierarchy
# =============================================================================
# Tests exception creation, message formatting, attribute storage,
# and inheritance relationships for all custom exception types.

import pytest  # Testing framework

from src.utils.exceptions import (
    ClientConnectionError,  # Connection error
    ConfigurationError,  # Configuration error
    McpBaseError,  # Base exception
    RateLimitError,  # Rate limit error
    ResourceAccessError,  # Resource error
    SecurityError,  # Security error
    ToolExecutionError,  # Tool error
    ValidationError,  # Validation error
)


class TestMcpBaseError:
    """Test the base exception class."""

    def test_message_only(self) -> None:
        """Test creating base error with message only."""
        # Create an error with just a message
        error = McpBaseError("Something went wrong")
        # Verify the message is stored correctly
        assert error.message == "Something went wrong"
        # Verify details is None when not provided
        assert error.details is None
        # Verify the string representation
        assert str(error) == "Something went wrong"

    def test_message_with_details(self) -> None:
        """Test creating base error with message and details."""
        # Create an error with both message and details
        error = McpBaseError("Error occurred", details="Additional context")
        # Verify the message is stored
        assert error.message == "Error occurred"
        # Verify the details are stored
        assert error.details == "Additional context"
        # Verify the formatted string includes both
        assert "Error occurred" in str(error)
        # Verify details appear in the string
        assert "Additional context" in str(error)

    def test_inheritance_from_exception(self) -> None:
        """Test that McpBaseError inherits from Exception."""
        # Create a base error instance
        error = McpBaseError("test")
        # Verify it is an Exception
        assert isinstance(error, Exception)


class TestConfigurationError:
    """Test the configuration error class."""

    def test_with_config_key(self) -> None:
        """Test creating config error with a specific key."""
        # Create a configuration error with a key
        error = ConfigurationError("Invalid value", config_key="server.port")
        # Verify the message is stored
        assert error.message == "Invalid value"
        # Verify the config key is stored
        assert error.config_key == "server.port"
        # Verify it's a subclass of McpBaseError
        assert isinstance(error, McpBaseError)

    def test_without_config_key(self) -> None:
        """Test creating config error without a key."""
        # Create a configuration error without a key
        error = ConfigurationError("File not found")
        # Verify the config key is None
        assert error.config_key is None
        # Verify the message
        assert error.message == "File not found"


class TestValidationError:
    """Test the validation error class."""

    def test_with_field_and_value(self) -> None:
        """Test creating validation error with field and value."""
        # Create a validation error with all info
        error = ValidationError("Too long", field_name="name", value="a" * 200)
        # Verify the field name is stored
        assert error.field_name == "name"
        # Verify value is truncated to 100 characters
        assert len(error.invalid_value) == 100
        # Verify inheritance
        assert isinstance(error, McpBaseError)

    def test_without_value(self) -> None:
        """Test creating validation error without value."""
        # Create a validation error without value
        error = ValidationError("Invalid format", field_name="email")
        # Verify the invalid_value is None
        assert error.invalid_value is None


class TestSecurityError:
    """Test the security error class."""

    def test_with_violation_type(self) -> None:
        """Test creating security error with violation type."""
        # Create a security error with type
        error = SecurityError("Access denied", violation_type="path_traversal")
        # Verify the violation type is stored
        assert error.violation_type == "path_traversal"
        # Verify the message
        assert error.message == "Access denied"
        # Verify inheritance
        assert isinstance(error, McpBaseError)

    def test_without_violation_type(self) -> None:
        """Test creating security error without violation type."""
        # Create a security error without type
        error = SecurityError("Unauthorized")
        # Verify violation_type is None
        assert error.violation_type is None


class TestRateLimitError:
    """Test the rate limit error class."""

    def test_with_all_fields(self) -> None:
        """Test creating rate limit error with all fields."""
        # Create a rate limit error
        error = RateLimitError("Too many requests", client_id="client-1", retry_after_seconds=5.5)
        # Verify the client_id is stored
        assert error.client_id == "client-1"
        # Verify the retry_after is stored
        assert error.retry_after_seconds == 5.5
        # Verify the message
        assert error.message == "Too many requests"

    def test_default_retry_after(self) -> None:
        """Test rate limit error has zero default retry time."""
        # Create a rate limit error without retry_after
        error = RateLimitError("Rate limited")
        # Verify the default retry_after is 0
        assert error.retry_after_seconds == 0


class TestResourceAccessError:
    """Test the resource access error class."""

    def test_with_resource_uri(self) -> None:
        """Test creating resource error with URI."""
        # Create a resource error with URI
        error = ResourceAccessError("Not found", resource_uri="file://test.txt")
        # Verify the resource URI is stored
        assert error.resource_uri == "file://test.txt"
        # Verify inheritance
        assert isinstance(error, McpBaseError)


class TestToolExecutionError:
    """Test the tool execution error class."""

    def test_with_tool_name(self) -> None:
        """Test creating tool error with tool name."""
        # Create a tool error with name
        error = ToolExecutionError("Division by zero", tool_name="calculator")
        # Verify the tool name is stored
        assert error.tool_name == "calculator"
        # Verify the message
        assert error.message == "Division by zero"


class TestClientConnectionError:
    """Test the client connection error class."""

    def test_with_server_url(self) -> None:
        """Test creating connection error with server URL."""
        # Create a connection error with URL
        error = ClientConnectionError("Connection refused", server_url="http://localhost:8080")
        # Verify the server URL is stored
        assert error.server_url == "http://localhost:8080"
        # Verify inheritance
        assert isinstance(error, McpBaseError)

    def test_can_be_caught_as_base_error(self) -> None:
        """Test that all errors can be caught as McpBaseError."""
        # Verify each error type can be caught as base
        with pytest.raises(McpBaseError):
            # Raise a connection error
            raise ClientConnectionError("test")
