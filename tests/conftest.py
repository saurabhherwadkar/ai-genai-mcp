# =============================================================================
# Shared Test Fixtures Module
# =============================================================================
# This module provides reusable pytest fixtures for all test modules.
# Fixtures include configuration loading, service instantiation,
# temporary directories, and mock data.

from pathlib import Path  # Object-oriented filesystem path handling

import pytest  # Testing framework
import yaml  # YAML serialization for test config files

from src.config.config_loader import (
    ConfigLoader,  # Configuration loader
    LoggingConfig,  # Logging configuration model
    ResourceConfig,  # Resource configuration model
    SecurityConfig,  # Security configuration model
    ToolConfig,  # Tool configuration model
)
from src.server.resources.file_reader import FileReaderService  # File reader service
from src.server.resources.system_info import SystemInfoService  # System info service
from src.server.tools.calculator import CalculatorService  # Calculator service
from src.server.tools.string_utils import StringService  # String service
from src.server.tools.weather import WeatherService  # Weather service
from src.utils.rate_limiter import TokenBucketRateLimiter  # Rate limiter
from src.utils.validator import InputValidator  # Input validator

# =============================================================================
# Configuration Fixtures
# =============================================================================


@pytest.fixture
def sample_config_dict() -> dict:
    """Provide a complete sample configuration dictionary for testing."""
    # Build a minimal but complete configuration dictionary
    config = {
        "server": {
            "host": "127.0.0.1",
            "port": 8080,
            "name": "test-server",
            "version": "1.0.0",
            "max_connections": 5,
            "request_timeout_seconds": 10,
            "transport": "stdio",
        },
        "client": {
            "server_url": "http://127.0.0.1:8080",
            "name": "test-client",
            "version": "1.0.0",
            "connection_timeout_seconds": 5,
            "max_retries": 2,
            "retry_delay_seconds": 1,
            "transport": "stdio",
        },
        "logging": {
            "level": "DEBUG",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "date_format": "%Y-%m-%d %H:%M:%S",
            "file_path": "logs/test.log",
            "max_file_size_bytes": 1048576,
            "backup_count": 2,
            "console_output": False,
        },
        "security": {
            "max_payload_size_bytes": 1048576,
            "allowed_origins": ["http://localhost"],
            "sanitize_inputs": True,
            "rate_limit_per_minute": 60,
        },
        "tools": {
            "calculator_precision": 10,
            "weather_api_url": "https://api.weather.test.com",
            "weather_api_key": "test-key-123",
            "string_max_length": 10000,
        },
        "resources": {
            "base_directory": "./test_data",
            "max_file_size_bytes": 5242880,
            "allowed_extensions": [".txt", ".json", ".csv", ".md"],
        },
    }
    # Return the complete test configuration
    return config


@pytest.fixture
def sample_config_path(tmp_path: Path, sample_config_dict: dict) -> Path:
    """Create a temporary settings.yaml file and return its path."""
    # Define the path for the test configuration file
    config_file = tmp_path / "settings.yaml"
    # Write the configuration dictionary as YAML
    with open(config_file, "w", encoding="utf-8") as f:
        # Serialize the config dict to YAML format
        yaml.dump(sample_config_dict, f, default_flow_style=False)
    # Return the path to the test config file
    return config_file


@pytest.fixture
def config_loader(sample_config_path: Path) -> ConfigLoader:
    """Create a ConfigLoader instance with the test configuration."""
    # Create and return a loader pointed at the test config
    return ConfigLoader(config_path=sample_config_path)


@pytest.fixture
def tool_config() -> ToolConfig:
    """Provide a ToolConfig instance with test values."""
    # Create a tool config with test precision and limits
    return ToolConfig(
        calculator_precision=10,
        weather_api_url="https://api.weather.test.com",
        weather_api_key="test-key",
        string_max_length=10000,
    )


@pytest.fixture
def resource_config(tmp_path: Path) -> ResourceConfig:
    """Provide a ResourceConfig instance with test values."""
    # Create a resource config with a temporary base directory
    return ResourceConfig(
        base_directory=str(tmp_path / "data"),
        max_file_size_bytes=5242880,
        allowed_extensions=[".txt", ".json", ".csv", ".md"],
    )


@pytest.fixture
def logging_config(tmp_path: Path) -> LoggingConfig:
    """Provide a LoggingConfig instance with test values."""
    # Create a logging config pointing to a temp log file
    return LoggingConfig(
        level="DEBUG",
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        date_format="%Y-%m-%d %H:%M:%S",
        file_path=str(tmp_path / "logs" / "test.log"),
        max_file_size_bytes=1048576,
        backup_count=2,
        console_output=False,
    )


@pytest.fixture
def security_config() -> SecurityConfig:
    """Provide a SecurityConfig instance with test values."""
    # Create a security config with standard test values
    return SecurityConfig(
        max_payload_size_bytes=1048576,
        allowed_origins=["http://localhost"],
        sanitize_inputs=True,
        rate_limit_per_minute=60,
    )


# =============================================================================
# Service Fixtures
# =============================================================================


@pytest.fixture
def calculator_service() -> CalculatorService:
    """Provide a CalculatorService instance for testing."""
    # Create a calculator with 10 decimal places of precision
    return CalculatorService(precision=10)


@pytest.fixture
def string_service() -> StringService:
    """Provide a StringService instance for testing."""
    # Create a string service with 10000 max character limit
    return StringService(max_length=10000)


@pytest.fixture
def weather_service() -> WeatherService:
    """Provide a WeatherService instance for testing."""
    # Create a weather service with test API configuration
    return WeatherService(
        api_url="https://api.weather.test.com",
        api_key="test-key",
    )


@pytest.fixture
def file_reader_service(tmp_path: Path) -> FileReaderService:
    """Provide a FileReaderService instance with temporary test directory."""
    # Create the test data directory
    data_dir = tmp_path / "data"
    # Make the data directory
    data_dir.mkdir(parents=True, exist_ok=True)
    # Create some test files
    (data_dir / "test.txt").write_text("Hello, World!", encoding="utf-8")
    # Create a JSON test file
    (data_dir / "data.json").write_text('{"key": "value"}', encoding="utf-8")
    # Create a markdown test file
    (data_dir / "readme.md").write_text("# Test README", encoding="utf-8")
    # Create the file reader service with test constraints
    return FileReaderService(
        base_directory=data_dir,
        max_file_size=5242880,
        allowed_extensions=[".txt", ".json", ".csv", ".md"],
    )


@pytest.fixture
def system_info_service() -> SystemInfoService:
    """Provide a SystemInfoService instance for testing."""
    # Create and return a system info service
    return SystemInfoService()


# =============================================================================
# Utility Fixtures
# =============================================================================


@pytest.fixture
def validator() -> InputValidator:
    """Provide an InputValidator instance for testing."""
    # Create and return an input validator
    return InputValidator()


@pytest.fixture
def rate_limiter() -> TokenBucketRateLimiter:
    """Provide a TokenBucketRateLimiter instance for testing."""
    # Create a rate limiter with 60 requests per minute
    return TokenBucketRateLimiter(max_requests_per_minute=60)


# =============================================================================
# Temporary Data Fixtures
# =============================================================================


@pytest.fixture
def temp_data_directory(tmp_path: Path) -> Path:
    """Create a temporary data directory with test files."""
    # Create the data directory
    data_dir = tmp_path / "data"
    # Make the directory
    data_dir.mkdir(parents=True, exist_ok=True)
    # Create a plain text test file
    (data_dir / "sample.txt").write_text(
        "This is a sample text file for testing.",
        encoding="utf-8",
    )
    # Create a JSON test file
    (data_dir / "config.json").write_text(
        '{"name": "test", "version": "1.0"}',
        encoding="utf-8",
    )
    # Create a CSV test file
    (data_dir / "data.csv").write_text(
        "name,age,city\nAlice,30,NYC\nBob,25,London",
        encoding="utf-8",
    )
    # Return the data directory path
    return data_dir
