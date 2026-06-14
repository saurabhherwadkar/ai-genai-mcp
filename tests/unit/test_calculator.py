# =============================================================================
# Unit Tests for Calculator Service
# =============================================================================
# Tests all mathematical operations, precision handling,
# error conditions, and input validation.

import pytest  # Testing framework

from src.server.tools.calculator import CalculatorService  # Calculator service
from src.utils.exceptions import (
    ToolExecutionError,  # Tool error
    ValidationError,  # Validation error
)


class TestCalculatorAdd:
    """Test the addition operation."""

    def test_positive_numbers(self, calculator_service: CalculatorService) -> None:
        """Test adding two positive numbers."""
        # Perform addition of positive values
        result = calculator_service.add(2.5, 3.5)
        # Verify the result
        assert result == 6.0

    def test_negative_numbers(self, calculator_service: CalculatorService) -> None:
        """Test adding two negative numbers."""
        # Perform addition of negative values
        result = calculator_service.add(-2.0, -3.0)
        # Verify the result
        assert result == -5.0

    def test_zero(self, calculator_service: CalculatorService) -> None:
        """Test adding zero."""
        # Add zero to a number
        result = calculator_service.add(5.0, 0.0)
        # Verify the result is unchanged
        assert result == 5.0

    def test_large_numbers(self, calculator_service: CalculatorService) -> None:
        """Test adding large numbers within safe range."""
        # Add large numbers
        result = calculator_service.add(1e10, 2e10)
        # Verify the result
        assert result == 3e10


class TestCalculatorSubtract:
    """Test the subtraction operation."""

    def test_positive_result(self, calculator_service: CalculatorService) -> None:
        """Test subtraction with positive result."""
        # Subtract smaller from larger
        result = calculator_service.subtract(10.0, 3.0)
        # Verify the result
        assert result == 7.0

    def test_negative_result(self, calculator_service: CalculatorService) -> None:
        """Test subtraction with negative result."""
        # Subtract larger from smaller
        result = calculator_service.subtract(3.0, 10.0)
        # Verify the negative result
        assert result == -7.0

    def test_equal_numbers(self, calculator_service: CalculatorService) -> None:
        """Test subtracting equal numbers gives zero."""
        # Subtract number from itself
        result = calculator_service.subtract(5.0, 5.0)
        # Verify the result is zero
        assert result == 0.0


class TestCalculatorMultiply:
    """Test the multiplication operation."""

    def test_positive_numbers(self, calculator_service: CalculatorService) -> None:
        """Test multiplying two positive numbers."""
        # Multiply positive values
        result = calculator_service.multiply(3.0, 4.0)
        # Verify the result
        assert result == 12.0

    def test_by_zero(self, calculator_service: CalculatorService) -> None:
        """Test multiplying by zero."""
        # Multiply by zero
        result = calculator_service.multiply(100.0, 0.0)
        # Verify the result is zero
        assert result == 0.0

    def test_negative_numbers(self, calculator_service: CalculatorService) -> None:
        """Test multiplying negative numbers."""
        # Multiply two negatives
        result = calculator_service.multiply(-3.0, -4.0)
        # Verify positive result
        assert result == 12.0

    def test_mixed_signs(self, calculator_service: CalculatorService) -> None:
        """Test multiplying positive by negative."""
        # Multiply mixed signs
        result = calculator_service.multiply(3.0, -4.0)
        # Verify negative result
        assert result == -12.0


class TestCalculatorDivide:
    """Test the division operation."""

    def test_normal_division(self, calculator_service: CalculatorService) -> None:
        """Test normal division."""
        # Divide evenly
        result = calculator_service.divide(10.0, 2.0)
        # Verify the result
        assert result == 5.0

    def test_fractional_result(self, calculator_service: CalculatorService) -> None:
        """Test division with fractional result."""
        # Divide with remainder
        result = calculator_service.divide(10.0, 3.0)
        # Verify approximate result
        assert abs(result - 3.3333333333) < 0.0001

    def test_division_by_zero(self, calculator_service: CalculatorService) -> None:
        """Test that division by zero raises ToolExecutionError."""
        # Attempt division by zero
        with pytest.raises(ToolExecutionError):
            # This should raise an error
            calculator_service.divide(10.0, 0.0)

    def test_zero_dividend(self, calculator_service: CalculatorService) -> None:
        """Test dividing zero by a number."""
        # Divide zero by a number
        result = calculator_service.divide(0.0, 5.0)
        # Verify the result is zero
        assert result == 0.0


class TestCalculatorPower:
    """Test the exponentiation operation."""

    def test_positive_exponent(self, calculator_service: CalculatorService) -> None:
        """Test raising to a positive power."""
        # Calculate 2^10
        result = calculator_service.power(2.0, 10.0)
        # Verify the result
        assert result == 1024.0

    def test_zero_exponent(self, calculator_service: CalculatorService) -> None:
        """Test raising to the power of zero."""
        # Any number to the power of 0
        result = calculator_service.power(5.0, 0.0)
        # Verify the result is 1
        assert result == 1.0

    def test_negative_exponent(self, calculator_service: CalculatorService) -> None:
        """Test raising to a negative power."""
        # Calculate 2^-1
        result = calculator_service.power(2.0, -1.0)
        # Verify the result
        assert result == 0.5

    def test_overflow_protection(self, calculator_service: CalculatorService) -> None:
        """Test that extreme exponents raise ToolExecutionError."""
        # Attempt computation that would overflow
        with pytest.raises((ToolExecutionError, ValidationError)):
            # Very large exponent should fail
            calculator_service.power(10.0, 1001.0)


class TestCalculatorSquareRoot:
    """Test the square root operation."""

    def test_perfect_square(self, calculator_service: CalculatorService) -> None:
        """Test square root of a perfect square."""
        # Calculate sqrt(144)
        result = calculator_service.square_root(144.0)
        # Verify the result
        assert result == 12.0

    def test_non_perfect_square(self, calculator_service: CalculatorService) -> None:
        """Test square root of a non-perfect square."""
        # Calculate sqrt(2)
        result = calculator_service.square_root(2.0)
        # Verify approximate result
        assert abs(result - 1.4142135624) < 0.0001

    def test_zero(self, calculator_service: CalculatorService) -> None:
        """Test square root of zero."""
        # Calculate sqrt(0)
        result = calculator_service.square_root(0.0)
        # Verify the result is zero
        assert result == 0.0

    def test_negative_number(self, calculator_service: CalculatorService) -> None:
        """Test that square root of negative raises ToolExecutionError."""
        # Attempt sqrt of negative number
        with pytest.raises(ToolExecutionError):
            # This should raise an error
            calculator_service.square_root(-4.0)


class TestCalculatorModulo:
    """Test the modulo operation."""

    def test_normal_modulo(self, calculator_service: CalculatorService) -> None:
        """Test normal modulo operation."""
        # Calculate 10 % 3
        result = calculator_service.modulo(10.0, 3.0)
        # Verify the result
        assert result == 1.0

    def test_modulo_by_zero(self, calculator_service: CalculatorService) -> None:
        """Test that modulo by zero raises ToolExecutionError."""
        # Attempt modulo by zero
        with pytest.raises(ToolExecutionError):
            # This should raise an error
            calculator_service.modulo(10.0, 0.0)

    def test_no_remainder(self, calculator_service: CalculatorService) -> None:
        """Test modulo with no remainder."""
        # Calculate 10 % 5
        result = calculator_service.modulo(10.0, 5.0)
        # Verify the result is zero
        assert result == 0.0


class TestCalculatorValidation:
    """Test input validation in the calculator."""

    def test_operand_too_large(self, calculator_service: CalculatorService) -> None:
        """Test that operands exceeding safe range are rejected."""
        # Attempt calculation with very large number
        with pytest.raises(ValidationError):
            # 1e16 exceeds the 1e15 safe limit
            calculator_service.add(1e16, 1.0)

    def test_operand_too_negative(self, calculator_service: CalculatorService) -> None:
        """Test that very negative operands are rejected."""
        # Attempt calculation with very negative number
        with pytest.raises(ValidationError):
            # -1e16 exceeds the -1e15 safe limit
            calculator_service.add(-1e16, 1.0)
