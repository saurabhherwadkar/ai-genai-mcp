# =============================================================================
# Weather Tool Module
# =============================================================================
# This module provides weather information retrieval as MCP tools.
# Uses a simulated API response for demonstration purposes.
# Business logic is in WeatherService; MCP registration is separate.

import hashlib  # Hash functions for deterministic simulation
from dataclasses import dataclass  # Lightweight data containers

from mcp.server.fastmcp import FastMCP  # MCP server framework

from src.config.config_loader import ToolConfig  # Tool configuration model
from src.utils.exceptions import (
    ToolExecutionError,  # Tool error exception
    ValidationError,  # Validation error exception
)
from src.utils.logger import get_logger  # Module-level logger factory
from src.utils.validator import InputValidator  # Input validation utility

# Create a logger instance for this module
logger = get_logger(__name__)

# List of valid weather conditions for simulation
WEATHER_CONDITIONS: list[str] = [
    "Sunny",  # Clear sky conditions
    "Cloudy",  # Overcast conditions
    "Rainy",  # Precipitation conditions
    "Snowy",  # Snow conditions
    "Windy",  # High wind conditions
    "Foggy",  # Fog/mist conditions
    "Partly Cloudy",  # Mixed conditions
    "Thunderstorm",  # Storm conditions
]


@dataclass
class WeatherResult:
    """Data container for weather information returned by the service."""

    # Name of the city the weather is for
    city: str
    # Temperature reading in Celsius
    temperature_celsius: float
    # Current weather condition description
    condition: str
    # Relative humidity percentage
    humidity_percent: int
    # Wind speed in kilometers per hour
    wind_speed_kmh: float


class WeatherService:
    """Provides weather data through simulated API responses."""

    def __init__(self, api_url: str, api_key: str) -> None:
        """Initialize the weather service with API configuration."""
        # Store the API base URL for weather requests
        self._api_url = api_url
        # Store the API key for authentication
        self._api_key = api_key
        # Create a validator instance for input checking
        self._validator = InputValidator()
        # Log the service initialization (without exposing the API key)
        logger.info("WeatherService initialized with API URL: %s", api_url)

    def get_current_weather(self, city: str) -> WeatherResult:
        """Get the current weather for the specified city."""
        # Validate the city name input
        validated_city = self._validate_city(city)
        # Generate a deterministic simulated weather response
        weather_data = self._simulate_api_response(validated_city)
        # Log the successful weather retrieval
        logger.info("Weather retrieved for city: %s", validated_city)
        # Return the weather result
        return weather_data

    def get_forecast(self, city: str, days: int) -> list[WeatherResult]:
        """Get a multi-day weather forecast for the specified city."""
        # Validate the city name input
        validated_city = self._validate_city(city)
        # Validate the number of forecast days
        self._validator.validate_numeric_range(days, 1, 7, "days")
        # Generate forecast entries for each requested day
        forecast: list[WeatherResult] = []
        # Iterate through each day of the forecast
        for day_offset in range(int(days)):
            # Create a unique seed for each day's simulation
            day_seed = f"{validated_city}_day_{day_offset}"
            # Generate the simulated weather for this day
            day_weather = self._simulate_api_response(validated_city, seed_suffix=day_seed)
            # Add the day's weather to the forecast list
            forecast.append(day_weather)
        # Log the successful forecast generation
        logger.info("Forecast generated for %s: %d days", validated_city, days)
        # Return the complete forecast list
        return forecast

    def _validate_city(self, city: str) -> str:
        """Validate and sanitize the city name input."""
        # Validate string length (max 100 characters for city names)
        self._validator.validate_string_length(city, 100, "city")
        # Sanitize the city name to remove dangerous characters
        sanitized_city = self._validator.sanitize_string(city)
        # Check that the sanitized city name is not empty
        if not sanitized_city:
            # Raise error for empty city name
            raise ValidationError(
                message="City name cannot be empty",
                field_name="city",
                value=city,
            )
        # Return the validated city name
        return sanitized_city

    def _simulate_api_response(
        self,
        city: str,
        seed_suffix: str = "",
    ) -> WeatherResult:
        """Generate a deterministic simulated weather response based on city name."""
        # Create a hash seed from the city name for deterministic results
        seed_string = f"{city.lower()}{seed_suffix}"
        # Generate a hash digest for deterministic pseudo-random values
        hash_digest = hashlib.md5(seed_string.encode(), usedforsecurity=False).hexdigest()
        # Extract temperature from first 4 hex characters (range -10 to 40)
        temp_raw = int(hash_digest[:4], 16) % 50 - 10
        # Convert to float for the temperature field
        temperature = float(temp_raw)
        # Extract humidity from next 2 hex characters (range 20 to 100)
        humidity = int(hash_digest[4:6], 16) % 81 + 20
        # Extract wind speed from next 2 hex characters (range 0 to 80)
        wind_speed = float(int(hash_digest[6:8], 16) % 80)
        # Select weather condition based on hash characters
        condition_index = int(hash_digest[8:10], 16) % len(WEATHER_CONDITIONS)
        # Get the weather condition string
        condition = WEATHER_CONDITIONS[condition_index]
        # Build and return the weather result dataclass
        return WeatherResult(
            city=city,
            temperature_celsius=temperature,
            condition=condition,
            humidity_percent=humidity,
            wind_speed_kmh=wind_speed,
        )


def register_weather_tools(mcp: FastMCP, config: ToolConfig) -> None:
    """Register all weather tools with the MCP server."""
    # Create the weather service with configured API settings
    service = WeatherService(api_url=config.weather_api_url, api_key=config.weather_api_key)
    # Log the tool registration
    logger.info("Registering weather tools with MCP server")

    @mcp.tool()
    def get_weather(city: str, forecast_days: int = 0) -> str:
        """Get current weather or forecast for a city.

        Args:
            city: The city name to get weather for
            forecast_days: Number of days for forecast (0 for current weather only, max 7)

        Returns:
            Weather information as a formatted string
        """
        # Log the incoming weather request
        logger.info("Weather tool called for city: %s, days: %d", city, forecast_days)
        try:
            # Check if a forecast was requested
            if forecast_days > 0:
                # Get the multi-day forecast
                forecast = service.get_forecast(city, forecast_days)
                # Format the forecast results as a readable string
                lines = [f"Weather forecast for {city} ({forecast_days} days):"]
                # Iterate through each day's forecast
                for i, day_weather in enumerate(forecast, start=1):
                    # Format each day's weather data
                    day_line = (
                        f"  Day {i}: {day_weather.condition}, "
                        f"{day_weather.temperature_celsius}°C, "
                        f"Humidity: {day_weather.humidity_percent}%, "
                        f"Wind: {day_weather.wind_speed_kmh} km/h"
                    )
                    # Add the formatted day line to the output
                    lines.append(day_line)
                # Join all lines and return the formatted forecast
                return "\n".join(lines)
            else:
                # Get current weather only
                weather = service.get_current_weather(city)
                # Format as a readable string
                result = (
                    f"Current weather for {weather.city}: "
                    f"{weather.condition}, "
                    f"Temperature: {weather.temperature_celsius}°C, "
                    f"Humidity: {weather.humidity_percent}%, "
                    f"Wind: {weather.wind_speed_kmh} km/h"
                )
                # Log the successful result
                logger.info("Weather result: %s", result[:100])
                # Return the formatted weather string
                return result
        except (ToolExecutionError, ValidationError) as error:
            # Log the expected error at warning level
            logger.warning("Weather tool error: %s", str(error))
            # Return the error message to the caller
            return f"Error: {error.message}"
        except Exception as error:
            # Log unexpected errors at error level
            logger.error("Unexpected weather tool error: %s", str(error))
            # Return a generic error message for unexpected failures
            return f"Error: An unexpected error occurred: {str(error)}"
