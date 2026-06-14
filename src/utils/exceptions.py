# =============================================================================
# Custom Exception Hierarchy for MCP Application
# =============================================================================
# This module defines all custom exceptions used throughout the application.
# Each exception has a single responsibility and clear semantic meaning.
# The hierarchy enables granular error handling at different layers.


class McpBaseError(Exception):
    """Base exception for all MCP application errors."""

    def __init__(self, message: str, details: str | None = None) -> None:
        # Store the human-readable error message
        self.message = message
        # Store optional additional details for debugging
        self.details = details
        # Call parent constructor with the formatted message
        super().__init__(self._format_message())

    def _format_message(self) -> str:
        """Format the exception message with optional details."""
        # Check if additional details were provided
        if self.details:
            # Combine message and details with a separator
            return f"{self.message} | Details: {self.details}"
        # Return just the message when no details exist
        return self.message


class ConfigurationError(McpBaseError):
    """Raised when configuration loading or validation fails."""

    def __init__(self, message: str, config_key: str | None = None) -> None:
        # Store the specific config key that caused the error
        self.config_key = config_key
        # Build details string from the config key if provided
        details = f"Config key: {config_key}" if config_key else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class ValidationError(McpBaseError):
    """Raised when input validation fails."""

    def __init__(self, message: str, field_name: str | None = None, value: str | None = None) -> None:
        # Store the field name that failed validation
        self.field_name = field_name
        # Store the invalid value (truncated for safety in logs)
        self.invalid_value = value[:100] if value else None
        # Build details from field and value information
        details = f"Field: {field_name}" if field_name else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class SecurityError(McpBaseError):
    """Raised when a security violation is detected."""

    def __init__(self, message: str, violation_type: str | None = None) -> None:
        # Store the type of security violation detected
        self.violation_type = violation_type
        # Build details from the violation type
        details = f"Violation: {violation_type}" if violation_type else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class RateLimitError(McpBaseError):
    """Raised when a client exceeds the configured rate limit."""

    def __init__(self, message: str, client_id: str | None = None, retry_after_seconds: float = 0) -> None:
        # Store the identifier of the rate-limited client
        self.client_id = client_id
        # Store how many seconds until the client can retry
        self.retry_after_seconds = retry_after_seconds
        # Build details from client and retry information
        details = f"Client: {client_id}, Retry after: {retry_after_seconds}s"
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class ResourceAccessError(McpBaseError):
    """Raised when resource access fails (file not found, permission denied, etc.)."""

    def __init__(self, message: str, resource_uri: str | None = None) -> None:
        # Store the URI of the resource that could not be accessed
        self.resource_uri = resource_uri
        # Build details from the resource URI
        details = f"Resource: {resource_uri}" if resource_uri else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class ToolExecutionError(McpBaseError):
    """Raised when a tool encounters an error during execution."""

    def __init__(self, message: str, tool_name: str | None = None) -> None:
        # Store the name of the tool that failed
        self.tool_name = tool_name
        # Build details from the tool name
        details = f"Tool: {tool_name}" if tool_name else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)


class ClientConnectionError(McpBaseError):
    """Raised when the client cannot connect to the server."""

    def __init__(self, message: str, server_url: str | None = None) -> None:
        # Store the server URL that could not be reached
        self.server_url = server_url
        # Build details from the server URL
        details = f"Server: {server_url}" if server_url else None
        # Initialize parent with message and details
        super().__init__(message=message, details=details)
