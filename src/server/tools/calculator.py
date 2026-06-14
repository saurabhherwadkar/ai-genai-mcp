# =============================================================================
# Calculator Tool Module
# =============================================================================
# This module provides mathematical operations as MCP tools.
# Business logic is in CalculatorService; MCP registration is separate.
# Supports basic arithmetic, exponentiation, square root, and modulo.

import math  # Mathematical functions for advanced operations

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


class CalculatorService:
    """Provides mathematical calculation operations with configurable precision."""

    def __init__(self, precision: int) -> None:
        """Initialize the calculator with the specified decimal precision."""
        # Store the decimal precision for rounding results
        self._precision = precision
        # Create a validator instance for input checking
        self._validator = InputValidator()
        # Log the service initialization
        logger.info("CalculatorService initialized with precision: %d", precision)

    def add(self, a: float, b: float) -> float:
        """Add two numbers together and return the result."""
        # Validate the first operand is within safe range
        self._validate_operand(a, "a")
        # Validate the second operand is within safe range
        self._validate_operand(b, "b")
        # Perform the addition operation
        result = a + b
        # Round the result to the configured precision
        return round(result, self._precision)

    def subtract(self, a: float, b: float) -> float:
        """Subtract the second number from the first and return the result."""
        # Validate the first operand is within safe range
        self._validate_operand(a, "a")
        # Validate the second operand is within safe range
        self._validate_operand(b, "b")
        # Perform the subtraction operation
        result = a - b
        # Round the result to the configured precision
        return round(result, self._precision)

    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers together and return the result."""
        # Validate the first operand is within safe range
        self._validate_operand(a, "a")
        # Validate the second operand is within safe range
        self._validate_operand(b, "b")
        # Perform the multiplication operation
        result = a * b
        # Round the result to the configured precision
        return round(result, self._precision)

    def divide(self, a: float, b: float) -> float:
        """Divide the first number by the second and return the result."""
        # Validate the first operand is within safe range
        self._validate_operand(a, "a")
        # Validate the second operand is within safe range
        self._validate_operand(b, "b")
        # Check for division by zero
        if b == 0:
            # Log the division by zero attempt
            logger.warning("Division by zero attempted: %f / 0", a)
            # Raise a tool execution error for division by zero
            raise ToolExecutionError(
                message="Division by zero is not allowed",
                tool_name="calculator",
            )
        # Perform the division operation
        result = a / b
        # Round the result to the configured precision
        return round(result, self._precision)

    def power(self, base: float, exponent: float) -> float:
        """Raise the base to the given exponent and return the result."""
        # Validate the base value is within safe range
        self._validate_operand(base, "base")
        # Validate the exponent is within a safe range to prevent overflow
        self._validator.validate_numeric_range(exponent, -1000, 1000, "exponent")
        try:
            # Perform the exponentiation operation
            result = math.pow(base, exponent)
        except (OverflowError, ValueError) as error:
            # Log the computation failure
            logger.error("Power computation failed: %s", str(error))
            # Raise a tool execution error for the overflow
            raise ToolExecutionError(
                message=f"Power computation error: {error}",
                tool_name="calculator",
            ) from error
        # Check if the result is finite (not infinity or NaN)
        if not math.isfinite(result):
            # Raise error for non-finite result
            raise ToolExecutionError(
                message="Result is not a finite number",
                tool_name="calculator",
            )
        # Round the result to the configured precision
        return round(result, self._precision)

    def square_root(self, value: float) -> float:
        """Calculate the square root of a non-negative number."""
        # Validate the input value is within safe range
        self._validate_operand(value, "value")
        # Check that the value is non-negative
        if value < 0:
            # Log the invalid input
            logger.warning("Square root of negative number attempted: %f", value)
            # Raise a tool execution error for negative input
            raise ToolExecutionError(
                message="Cannot calculate square root of a negative number",
                tool_name="calculator",
            )
        # Perform the square root calculation
        result = math.sqrt(value)
        # Round the result to the configured precision
        return round(result, self._precision)

    def modulo(self, a: float, b: float) -> float:
        """Calculate the remainder of dividing a by b."""
        # Validate the first operand is within safe range
        self._validate_operand(a, "a")
        # Validate the second operand is within safe range
        self._validate_operand(b, "b")
        # Check for modulo by zero
        if b == 0:
            # Log the modulo by zero attempt
            logger.warning("Modulo by zero attempted: %f %% 0", a)
            # Raise a tool execution error for modulo by zero
            raise ToolExecutionError(
                message="Modulo by zero is not allowed",
                tool_name="calculator",
            )
        # Perform the modulo operation
        result = a % b
        # Round the result to the configured precision
        return round(result, self._precision)

    def _validate_operand(self, value: float, field_name: str) -> None:
        """Validate that an operand is within the safe computation range."""
        # Define safe boundaries for floating point calculations
        max_safe_value = 1e15
        # Use the validator to check the numeric range
        self._validator.validate_numeric_range(
            value=value,
            min_val=-max_safe_value,
            max_val=max_safe_value,
            field_name=field_name,
        )


def register_calculator_tools(mcp: FastMCP, config: ToolConfig) -> None:
    """Register all calculator tools with the MCP server."""
    # Create the calculator service with configured precision
    service = CalculatorService(precision=config.calculator_precision)
    # Log the tool registration
    logger.info("Registering calculator tools with MCP server")

    @mcp.tool()
    def calculate(operation: str, a: float, b: float = 0) -> str:
        """Perform a mathematical calculation.

        Args:
            operation: The math operation (add, subtract, multiply, divide, power, sqrt, modulo)
            a: The first number
            b: The second number (not used for sqrt)

        Returns:
            The calculation result as a string
        """
        # Log the incoming calculation request
        logger.info("Calculator tool called: %s(%f, %f)", operation, a, b)
        try:
            # Create a validator for the operation
            validator = InputValidator()
            # Define the list of valid operations
            valid_operations = ["add", "subtract", "multiply", "divide", "power", "sqrt", "modulo"]
            # Validate that the operation is allowed
            validated_op = validator.validate_operation(operation, valid_operations)
            # Route to the appropriate calculation method
            if validated_op == "add":
                # Execute addition operation
                result = service.add(a, b)
            elif validated_op == "subtract":
                # Execute subtraction operation
                result = service.subtract(a, b)
            elif validated_op == "multiply":
                # Execute multiplication operation
                result = service.multiply(a, b)
            elif validated_op == "divide":
                # Execute division operation
                result = service.divide(a, b)
            elif validated_op == "power":
                # Execute exponentiation operation
                result = service.power(a, b)
            elif validated_op == "sqrt":
                # Execute square root operation (uses only first operand)
                result = service.square_root(a)
            elif validated_op == "modulo":
                # Execute modulo operation
                result = service.modulo(a, b)
            else:
                # This branch should never be reached due to validation
                raise ToolExecutionError(
                    message=f"Unhandled operation: {validated_op}",
                    tool_name="calculator",
                )
            # Log the successful calculation result
            logger.info("Calculator result: %s", str(result))
            # Return the result as a formatted string
            return f"Result: {result}"
        except (ToolExecutionError, ValidationError) as error:
            # Log the expected error at warning level
            logger.warning("Calculator tool error: %s", str(error))
            # Return the error message to the caller
            return f"Error: {error.message}"
        except Exception as error:
            # Log unexpected errors at error level
            logger.error("Unexpected calculator error: %s", str(error))
            # Return a generic error message for unexpected failures
            return f"Error: An unexpected error occurred: {str(error)}"
