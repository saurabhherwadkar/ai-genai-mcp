# =============================================================================
# Unit Tests for Weather Service
# =============================================================================
# Tests weather data retrieval, forecast generation, deterministic
# simulation, city validation, and error handling.

import pytest  # Testing framework

from src.server.tools.weather import (
    WeatherResult,  # Weather result type
    WeatherService,  # Weather service
)
from src.utils.exceptions import ValidationError  # Validation error


class TestWeatherGetCurrent:
    """Test the current weather retrieval."""

    def test_returns_weather_result(self, weather_service: WeatherService) -> None:
        """Test that get_current_weather returns a WeatherResult."""
        # Get current weather for a city
        result = weather_service.get_current_weather("London")
        # Verify the return type
        assert isinstance(result, WeatherResult)

    def test_city_name_preserved(self, weather_service: WeatherService) -> None:
        """Test that the city name is preserved in the result."""
        # Get weather for a specific city
        result = weather_service.get_current_weather("Tokyo")
        # Verify the city name is in the result
        assert result.city == "Tokyo"

    def test_temperature_in_range(self, weather_service: WeatherService) -> None:
        """Test that temperature is within realistic range."""
        # Get weather data
        result = weather_service.get_current_weather("Paris")
        # Verify temperature is between -10 and 40
        assert -10 <= result.temperature_celsius <= 40

    def test_humidity_in_range(self, weather_service: WeatherService) -> None:
        """Test that humidity is within valid range."""
        # Get weather data
        result = weather_service.get_current_weather("Berlin")
        # Verify humidity is between 20 and 100
        assert 20 <= result.humidity_percent <= 100

    def test_wind_speed_non_negative(self, weather_service: WeatherService) -> None:
        """Test that wind speed is non-negative."""
        # Get weather data
        result = weather_service.get_current_weather("Sydney")
        # Verify wind speed is non-negative
        assert result.wind_speed_kmh >= 0

    def test_deterministic_results(self, weather_service: WeatherService) -> None:
        """Test that the same city always returns the same weather."""
        # Get weather twice for the same city
        result1 = weather_service.get_current_weather("London")
        # Get weather again
        result2 = weather_service.get_current_weather("London")
        # Verify results are identical
        assert result1.temperature_celsius == result2.temperature_celsius
        # Verify conditions match
        assert result1.condition == result2.condition

    def test_different_cities_different_results(self, weather_service: WeatherService) -> None:
        """Test that different cities get different weather."""
        # Get weather for two different cities
        result1 = weather_service.get_current_weather("London")
        # Get weather for another city
        result2 = weather_service.get_current_weather("Tokyo")
        # At least one field should differ (very unlikely to be identical)
        differs = (
            result1.temperature_celsius != result2.temperature_celsius
            or result1.condition != result2.condition
            or result1.humidity_percent != result2.humidity_percent
        )
        # Verify they differ
        assert differs


class TestWeatherGetForecast:
    """Test the weather forecast retrieval."""

    def test_returns_correct_number_of_days(self, weather_service: WeatherService) -> None:
        """Test that forecast returns the requested number of days."""
        # Get a 3-day forecast
        result = weather_service.get_forecast("London", 3)
        # Verify 3 entries are returned
        assert len(result) == 3

    def test_single_day_forecast(self, weather_service: WeatherService) -> None:
        """Test getting a 1-day forecast."""
        # Get a 1-day forecast
        result = weather_service.get_forecast("Paris", 1)
        # Verify 1 entry is returned
        assert len(result) == 1

    def test_maximum_days(self, weather_service: WeatherService) -> None:
        """Test getting the maximum 7-day forecast."""
        # Get a 7-day forecast
        result = weather_service.get_forecast("Tokyo", 7)
        # Verify 7 entries are returned
        assert len(result) == 7

    def test_each_day_has_valid_data(self, weather_service: WeatherService) -> None:
        """Test that each forecast day has valid data."""
        # Get a 5-day forecast
        forecast = weather_service.get_forecast("Berlin", 5)
        # Verify each day's data
        for day in forecast:
            # Check it's a WeatherResult
            assert isinstance(day, WeatherResult)
            # Check temperature is in range
            assert -10 <= day.temperature_celsius <= 40

    def test_invalid_days_below_minimum(self, weather_service: WeatherService) -> None:
        """Test that zero days raises ValidationError."""
        # Attempt to get 0-day forecast
        with pytest.raises(ValidationError):
            # Days must be at least 1
            weather_service.get_forecast("London", 0)

    def test_invalid_days_above_maximum(self, weather_service: WeatherService) -> None:
        """Test that too many days raises ValidationError."""
        # Attempt to get 8-day forecast
        with pytest.raises(ValidationError):
            # Days must be at most 7
            weather_service.get_forecast("London", 8)


class TestWeatherCityValidation:
    """Test city name validation."""

    def test_empty_city_name(self, weather_service: WeatherService) -> None:
        """Test that empty city name raises ValidationError."""
        # Attempt with empty city name
        with pytest.raises(ValidationError):
            # Empty string should fail
            weather_service.get_current_weather("")

    def test_very_long_city_name(self, weather_service: WeatherService) -> None:
        """Test that very long city name raises ValidationError."""
        # Create a city name that exceeds 100 characters
        long_name = "A" * 101
        # Attempt with oversized name
        with pytest.raises(ValidationError):
            # Name exceeds 100 character limit
            weather_service.get_current_weather(long_name)

    def test_city_with_spaces(self, weather_service: WeatherService) -> None:
        """Test that city names with spaces are accepted."""
        # Get weather for a multi-word city
        result = weather_service.get_current_weather("New York")
        # Verify it works
        assert result.city == "New York"

    def test_city_with_special_characters(self, weather_service: WeatherService) -> None:
        """Test that city names with accents are accepted."""
        # Get weather for a city with special characters
        result = weather_service.get_current_weather("São Paulo")
        # Verify it works
        assert result.city == "São Paulo"


class TestWeatherResult:
    """Test the WeatherResult dataclass."""

    def test_dataclass_fields(self) -> None:
        """Test that WeatherResult has all expected fields."""
        # Create a weather result
        result = WeatherResult(
            city="Test City",
            temperature_celsius=25.0,
            condition="Sunny",
            humidity_percent=50,
            wind_speed_kmh=10.0,
        )
        # Verify all fields
        assert result.city == "Test City"
        # Check temperature
        assert result.temperature_celsius == 25.0
        # Check condition
        assert result.condition == "Sunny"
        # Check humidity
        assert result.humidity_percent == 50
        # Check wind speed
        assert result.wind_speed_kmh == 10.0
