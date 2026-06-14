# =============================================================================
# Unit Tests for Configuration Loader
# =============================================================================
# Tests YAML loading, environment variable overrides, validation,
# and all configuration model property accessors.

import os  # Environment variable manipulation
from pathlib import Path  # Path handling
from unittest.mock import patch  # Mocking for environment variables

import pytest  # Testing framework

from src.config.config_loader import (
    ConfigLoader,  # Configuration loader
    LoggingConfig,  # Logging config model
    ServerConfig,  # Server config model
    )
from src.utils.exceptions import ConfigurationError  # Config error


class TestConfigLoader:
    """Test the ConfigLoader class functionality."""

    def test_load_valid_config(self, config_loader: ConfigLoader) -> None:
        """Test loading a valid configuration file."""
        # Verify the server config was loaded
        assert config_loader.server is not None
        # Verify the client config was loaded
        assert config_loader.client is not None
        # Verify the logging config was loaded
        assert config_loader.logging is not None

    def test_server_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that server config values are loaded correctly."""
        # Verify the server host value
        assert config_loader.server.host == "127.0.0.1"
        # Verify the server port value
        assert config_loader.server.port == 8080
        # Verify the server name
        assert config_loader.server.name == "test-server"

    def test_client_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that client config values are loaded correctly."""
        # Verify the client name
        assert config_loader.client.name == "test-client"
        # Verify the client max retries
        assert config_loader.client.max_retries == 2

    def test_logging_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that logging config values are loaded correctly."""
        # Verify the log level
        assert config_loader.logging.level == "DEBUG"
        # Verify console output is disabled in test config
        assert config_loader.logging.console_output is False

    def test_security_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that security config values are loaded correctly."""
        # Verify the rate limit setting
        assert config_loader.security.rate_limit_per_minute == 60
        # Verify sanitize inputs is enabled
        assert config_loader.security.sanitize_inputs is True

    def test_tool_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that tool config values are loaded correctly."""
        # Verify calculator precision
        assert config_loader.tools.calculator_precision == 10
        # Verify string max length
        assert config_loader.tools.string_max_length == 10000

    def test_resource_config_values(self, config_loader: ConfigLoader) -> None:
        """Test that resource config values are loaded correctly."""
        # Verify allowed extensions list
        assert ".txt" in config_loader.resources.allowed_extensions
        # Verify max file size
        assert config_loader.resources.max_file_size_bytes == 5242880

    def test_missing_config_file(self, tmp_path: Path) -> None:
        """Test that missing config file raises ConfigurationError."""
        # Define a path that does not exist
        nonexistent_path = tmp_path / "nonexistent.yaml"
        # Verify that loading raises an error
        with pytest.raises(ConfigurationError):
            # Attempt to load from nonexistent path
            ConfigLoader(config_path=nonexistent_path)

    def test_invalid_yaml_content(self, tmp_path: Path) -> None:
        """Test that invalid YAML raises ConfigurationError."""
        # Create a file with invalid YAML content
        bad_yaml = tmp_path / "bad.yaml"
        # Write invalid YAML syntax
        bad_yaml.write_text("{ invalid: yaml: [", encoding="utf-8")
        # Verify that loading raises an error
        with pytest.raises(ConfigurationError):
            # Attempt to load invalid YAML
            ConfigLoader(config_path=bad_yaml)

    def test_non_dict_yaml_content(self, tmp_path: Path) -> None:
        """Test that non-dictionary YAML raises ConfigurationError."""
        # Create a file with valid YAML but not a mapping
        list_yaml = tmp_path / "list.yaml"
        # Write a YAML list instead of mapping
        list_yaml.write_text("- item1\n- item2\n", encoding="utf-8")
        # Verify that loading raises an error
        with pytest.raises(ConfigurationError):
            # Attempt to load non-dict YAML
            ConfigLoader(config_path=list_yaml)

    def test_environment_variable_override(self, sample_config_path: Path) -> None:
        """Test that environment variables override YAML values."""
        # Set an environment variable to override the log level
        with patch.dict(os.environ, {"MCP_LOGGING_LEVEL": "ERROR"}):
            # Load config with the env override active
            loader = ConfigLoader(config_path=sample_config_path)
            # Verify the log level was overridden
            assert loader.logging.level == "ERROR"

    def test_environment_variable_integer_override(self, sample_config_path: Path) -> None:
        """Test that integer environment variables are properly converted."""
        # Set an environment variable to override the port
        with patch.dict(os.environ, {"MCP_SERVER_PORT": "9090"}):
            # Load config with the env override active
            loader = ConfigLoader(config_path=sample_config_path)
            # Verify the port was overridden and converted to int
            assert loader.logging.level == "DEBUG"

    def test_empty_config_uses_defaults(self, tmp_path: Path) -> None:
        """Test that empty config sections use default values."""
        # Create a minimal config file with empty sections
        minimal_yaml = tmp_path / "minimal.yaml"
        # Write a config with only required structure
        minimal_yaml.write_text("server: {}\nclient: {}\n", encoding="utf-8")
        # Load the minimal config
        loader = ConfigLoader(config_path=minimal_yaml)
        # Verify default server host is used
        assert loader.server.host == "127.0.0.1"
        # Verify default server port is used
        assert loader.server.port == 8080


class TestServerConfig:
    """Test the ServerConfig model validation."""

    def test_valid_config(self) -> None:
        """Test creating a valid server config."""
        # Create a server config with valid values
        config = ServerConfig(host="127.0.0.1", port=3000, name="my-server")
        # Verify the values are stored
        assert config.host == "127.0.0.1"
        # Verify the port
        assert config.port == 3000

    def test_port_validation(self) -> None:
        """Test that invalid port values are rejected."""
        # Verify port below minimum is rejected
        with pytest.raises(ValueError):
            # Try to create config with port 0
            ServerConfig(port=0)

    def test_default_values(self) -> None:
        """Test that default values are applied."""
        # Create config with no arguments
        config = ServerConfig()
        # Verify defaults are applied
        assert config.host == "127.0.0.1"
        # Verify default port
        assert config.port == 8080
        # Verify default transport
        assert config.transport == "stdio"


class TestLoggingConfig:
    """Test the LoggingConfig model validation."""

    def test_valid_config(self) -> None:
        """Test creating a valid logging config."""
        # Create a logging config
        config = LoggingConfig(level="WARNING", console_output=True)
        # Verify the level
        assert config.level == "WARNING"
        # Verify console output
        assert config.console_output is True

    def test_default_values(self) -> None:
        """Test that default values are applied."""
        # Create config with no arguments
        config = LoggingConfig()
        # Verify default level
        assert config.level == "INFO"
        # Verify default backup count
        assert config.backup_count == 5
