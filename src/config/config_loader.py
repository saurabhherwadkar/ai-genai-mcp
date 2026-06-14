# =============================================================================
# Configuration Loader Module
# =============================================================================
# This module handles loading, validating, and providing access to all
# application configuration from settings.yaml with environment variable
# override support. Uses Pydantic models for type-safe configuration.

import os  # Provides access to environment variables
from pathlib import Path  # Object-oriented filesystem path handling

import yaml  # YAML file parsing library
from pydantic import (
    BaseModel,  # Base class for validated data models
    Field,  # Field configuration for model attributes
)

from src.utils.exceptions import ConfigurationError  # Custom config error type

# =============================================================================
# Pydantic Configuration Models
# =============================================================================
# Each model represents one section of the settings.yaml file.
# Pydantic validates types and applies defaults automatically.


class ServerConfig(BaseModel):
    """Configuration model for the MCP server settings."""

    # Host address the server binds to
    host: str = Field(default="127.0.0.1")
    # Port number the server listens on
    port: int = Field(default=8080, ge=1, le=65535)
    # Server name advertised during MCP initialization
    name: str = Field(default="mcp-python-server")
    # Server version string
    version: str = Field(default="1.0.0")
    # Maximum concurrent client connections allowed
    max_connections: int = Field(default=10, ge=1, le=1000)
    # Request timeout in seconds
    request_timeout_seconds: int = Field(default=30, ge=1, le=300)
    # Transport type used for communication
    transport: str = Field(default="stdio")


class ClientConfig(BaseModel):
    """Configuration model for the MCP client settings."""

    # Server URL the client connects to
    server_url: str = Field(default="http://127.0.0.1:8080")
    # Client name sent during initialization
    name: str = Field(default="mcp-python-client")
    # Client version string
    version: str = Field(default="1.0.0")
    # Connection timeout in seconds
    connection_timeout_seconds: int = Field(default=10, ge=1, le=120)
    # Maximum retry attempts on connection failure
    max_retries: int = Field(default=3, ge=0, le=10)
    # Delay between retries in seconds
    retry_delay_seconds: int = Field(default=2, ge=1, le=60)
    # Transport type used for communication
    transport: str = Field(default="stdio")


class LoggingConfig(BaseModel):
    """Configuration model for the logging subsystem."""

    # Log level threshold for output filtering
    level: str = Field(default="INFO")
    # Format pattern for log entries
    format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    # Date format used in log timestamps
    date_format: str = Field(default="%Y-%m-%d %H:%M:%S")
    # File path for persistent log storage
    file_path: str = Field(default="logs/mcp_application.log")
    # Maximum log file size before rotation in bytes
    max_file_size_bytes: int = Field(default=10485760, ge=1024)
    # Number of rotated log file backups to keep
    backup_count: int = Field(default=5, ge=0, le=100)
    # Whether to also print logs to the console
    console_output: bool = Field(default=True)


class SecurityConfig(BaseModel):
    """Configuration model for security settings."""

    # Maximum allowed request payload size in bytes
    max_payload_size_bytes: int = Field(default=1048576, ge=1024)
    # List of allowed CORS origins for SSE transport
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost"])
    # Whether to enable input sanitization
    sanitize_inputs: bool = Field(default=True)
    # Maximum requests per minute per client
    rate_limit_per_minute: int = Field(default=60, ge=1, le=10000)


class ToolConfig(BaseModel):
    """Configuration model for tool-specific settings."""

    # Decimal precision for calculator results
    calculator_precision: int = Field(default=10, ge=1, le=50)
    # Base URL for the weather API
    weather_api_url: str = Field(default="https://api.weather.example.com")
    # API key for weather service authentication
    weather_api_key: str = Field(default="")
    # Maximum input length for string operations
    string_max_length: int = Field(default=10000, ge=1)


class ResourceConfig(BaseModel):
    """Configuration model for resource access settings."""

    # Base directory for file-based resources
    base_directory: str = Field(default="./data")
    # Maximum file size readable in bytes
    max_file_size_bytes: int = Field(default=5242880, ge=1024)
    # Allowed file extensions for resource access
    allowed_extensions: list[str] = Field(
        default_factory=lambda: [".txt", ".json", ".csv", ".md"]
    )


# =============================================================================
# Configuration Loader Class
# =============================================================================


class ConfigLoader:
    """Loads and validates application configuration from YAML files."""

    # Prefix for environment variable overrides
    ENV_PREFIX = "MCP_"

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize the configuration loader with path to settings file."""
        # Determine the configuration file path
        self._config_path = config_path or self._get_default_config_path()
        # Load and parse the raw YAML data
        self._raw_config = self._load_yaml_file()
        # Apply any environment variable overrides
        self._apply_environment_overrides()
        # Build validated configuration model objects
        self._server_config = self._build_server_config()
        # Build the client configuration model
        self._client_config = self._build_client_config()
        # Build the logging configuration model
        self._logging_config = self._build_logging_config()
        # Build the security configuration model
        self._security_config = self._build_security_config()
        # Build the tool-specific configuration model
        self._tool_config = self._build_tool_config()
        # Build the resource access configuration model
        self._resource_config = self._build_resource_config()

    def _get_default_config_path(self) -> Path:
        """Determine the default configuration file path."""
        # Navigate from this file to the project root config directory
        project_root = Path(__file__).parent.parent.parent
        # Build the full path to the settings file
        default_path = project_root / "config" / "settings.yaml"
        # Return the resolved absolute path
        return default_path.resolve()

    def _load_yaml_file(self) -> dict:
        """Load and parse the YAML configuration file."""
        # Verify the configuration file exists on disk
        if not self._config_path.exists():
            # Raise error if config file is missing
            raise ConfigurationError(
                message=f"Configuration file not found: {self._config_path}",
                config_key="config_path",
            )
        try:
            # Open the configuration file for reading
            with open(self._config_path, "r", encoding="utf-8") as config_file:
                # Parse YAML content into a Python dictionary
                parsed_config = yaml.safe_load(config_file)
            # Validate that the parsed content is a dictionary
            if not isinstance(parsed_config, dict):
                # Raise error for invalid YAML structure
                raise ConfigurationError(
                    message="Configuration file must contain a YAML mapping",
                    config_key="root",
                )
            # Return the successfully parsed configuration
            return parsed_config
        except yaml.YAMLError as yaml_error:
            # Wrap YAML parsing errors in our custom exception
            raise ConfigurationError(
                message=f"Failed to parse YAML: {yaml_error}",
                config_key="yaml_syntax",
            ) from yaml_error

    def _apply_environment_overrides(self) -> None:
        """Override configuration values with environment variables."""
        # Iterate through all environment variables
        for env_key, env_value in os.environ.items():
            # Check if the variable starts with our prefix
            if not env_key.startswith(self.ENV_PREFIX):
                # Skip variables without our prefix
                continue
            # Remove the prefix and split into path segments
            config_path = env_key[len(self.ENV_PREFIX):].lower().split("_")
            # Apply the override to the raw configuration dictionary
            self._set_nested_value(self._raw_config, config_path, env_value)

    def _set_nested_value(self, config: dict, path: list[str], value: str) -> None:
        """Set a value in a nested dictionary using a path list."""
        # Navigate to the parent of the target key
        current = config
        # Iterate through all path segments except the last
        for segment in path[:-1]:
            # Check if the segment exists and is a dictionary
            if segment in current and isinstance(current[segment], dict):
                # Move deeper into the nested structure
                current = current[segment]
            else:
                # Path does not exist in config, skip this override
                return
        # Check if the final key exists in the current level
        if path[-1] in current:
            # Convert the string value to match the existing type
            current[path[-1]] = self._convert_value(value, current[path[-1]])

    def _convert_value(self, new_value: str, existing_value: object) -> object:
        """Convert a string environment variable to match the existing config type."""
        # Handle integer conversion
        if isinstance(existing_value, int):
            try:
                # Convert string to integer
                return int(new_value)
            except ValueError:
                # Return original if conversion fails
                return existing_value
        # Handle boolean conversion
        if isinstance(existing_value, bool):
            # Convert common boolean string representations
            return new_value.lower() in ("true", "1", "yes")
        # Handle float conversion
        if isinstance(existing_value, float):
            try:
                # Convert string to float
                return float(new_value)
            except ValueError:
                # Return original if conversion fails
                return existing_value
        # Return string value for string types and unknown types
        return new_value

    def _build_server_config(self) -> ServerConfig:
        """Build and validate the server configuration model."""
        # Extract the server section from raw config
        server_data = self._raw_config.get("server", {})
        # Create and validate the Pydantic model
        return ServerConfig(**server_data)

    def _build_client_config(self) -> ClientConfig:
        """Build and validate the client configuration model."""
        # Extract the client section from raw config
        client_data = self._raw_config.get("client", {})
        # Create and validate the Pydantic model
        return ClientConfig(**client_data)

    def _build_logging_config(self) -> LoggingConfig:
        """Build and validate the logging configuration model."""
        # Extract the logging section from raw config
        logging_data = self._raw_config.get("logging", {})
        # Create and validate the Pydantic model
        return LoggingConfig(**logging_data)

    def _build_security_config(self) -> SecurityConfig:
        """Build and validate the security configuration model."""
        # Extract the security section from raw config
        security_data = self._raw_config.get("security", {})
        # Create and validate the Pydantic model
        return SecurityConfig(**security_data)

    def _build_tool_config(self) -> ToolConfig:
        """Build and validate the tool configuration model."""
        # Extract the tools section from raw config
        tool_data = self._raw_config.get("tools", {})
        # Create and validate the Pydantic model
        return ToolConfig(**tool_data)

    def _build_resource_config(self) -> ResourceConfig:
        """Build and validate the resource configuration model."""
        # Extract the resources section from raw config
        resource_data = self._raw_config.get("resources", {})
        # Create and validate the Pydantic model
        return ResourceConfig(**resource_data)

    @property
    def server(self) -> ServerConfig:
        """Access the validated server configuration."""
        # Return the cached server configuration model
        return self._server_config

    @property
    def client(self) -> ClientConfig:
        """Access the validated client configuration."""
        # Return the cached client configuration model
        return self._client_config

    @property
    def logging(self) -> LoggingConfig:
        """Access the validated logging configuration."""
        # Return the cached logging configuration model
        return self._logging_config

    @property
    def security(self) -> SecurityConfig:
        """Access the validated security configuration."""
        # Return the cached security configuration model
        return self._security_config

    @property
    def tools(self) -> ToolConfig:
        """Access the validated tool configuration."""
        # Return the cached tool configuration model
        return self._tool_config

    @property
    def resources(self) -> ResourceConfig:
        """Access the validated resource configuration."""
        # Return the cached resource configuration model
        return self._resource_config
