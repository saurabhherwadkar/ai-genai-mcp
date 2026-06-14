# =============================================================================
# String Utilities Tool Module
# =============================================================================
# This module provides text manipulation operations as MCP tools.
# Business logic is in StringService; MCP registration is separate.
# Supports reversing, counting, case conversion, and text replacement.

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


class StringService:
    """Provides text manipulation operations with input validation."""

    def __init__(self, max_length: int) -> None:
        """Initialize the string service with maximum input length limit."""
        # Store the maximum allowed input string length
        self._max_length = max_length
        # Create a validator instance for input checking
        self._validator = InputValidator()
        # Log the service initialization
        logger.info("StringService initialized with max_length: %d", max_length)

    def _validate_input(self, text: str, field_name: str = "text") -> str:
        """Validate and sanitize the input string."""
        # Validate the string length against the configured maximum
        self._validator.validate_string_length(text, self._max_length, field_name)
        # Sanitize the input to remove dangerous characters
        sanitized = self._validator.sanitize_string(text)
        # Return the validated and sanitized string
        return sanitized

    def reverse(self, text: str) -> str:
        """Reverse the characters in the given text."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Reverse the string using slice notation
        reversed_text = validated_text[::-1]
        # Return the reversed result
        return reversed_text

    def count_words(self, text: str) -> int:
        """Count the number of words in the given text."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Split on whitespace and count non-empty parts
        words = validated_text.split()
        # Return the word count
        return len(words)

    def to_uppercase(self, text: str) -> str:
        """Convert all characters in the text to uppercase."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Convert to uppercase using built-in method
        uppercase_text = validated_text.upper()
        # Return the uppercase result
        return uppercase_text

    def to_lowercase(self, text: str) -> str:
        """Convert all characters in the text to lowercase."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Convert to lowercase using built-in method
        lowercase_text = validated_text.lower()
        # Return the lowercase result
        return lowercase_text

    def to_title_case(self, text: str) -> str:
        """Convert the text to title case (capitalize first letter of each word)."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Convert to title case using built-in method
        title_text = validated_text.title()
        # Return the title case result
        return title_text

    def count_characters(self, text: str) -> dict[str, int]:
        """Count total characters, letters, digits, and spaces in the text."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Count total number of characters
        total_chars = len(validated_text)
        # Count alphabetic characters
        letter_count = sum(1 for char in validated_text if char.isalpha())
        # Count numeric digit characters
        digit_count = sum(1 for char in validated_text if char.isdigit())
        # Count whitespace characters
        space_count = sum(1 for char in validated_text if char.isspace())
        # Build and return the character count dictionary
        return {
            "total": total_chars,
            "letters": letter_count,
            "digits": digit_count,
            "spaces": space_count,
        }

    def replace_text(self, text: str, old: str, new: str) -> str:
        """Replace all occurrences of old substring with new substring."""
        # Validate the main text input
        validated_text = self._validate_input(text)
        # Validate the search substring
        self._validator.validate_string_length(old, self._max_length, "old_text")
        # Validate the replacement substring
        self._validator.validate_string_length(new, self._max_length, "new_text")
        # Perform the replacement operation
        replaced_text = validated_text.replace(old, new)
        # Return the result with replacements applied
        return replaced_text

    def truncate(self, text: str, max_len: int, suffix: str = "...") -> str:
        """Truncate text to the specified length with an optional suffix."""
        # Validate the input text
        validated_text = self._validate_input(text)
        # Check if truncation is necessary
        if len(validated_text) <= max_len:
            # Return the original text if within limits
            return validated_text
        # Calculate the cutoff point accounting for the suffix length
        cutoff = max_len - len(suffix)
        # Ensure cutoff is not negative
        if cutoff < 0:
            # Set cutoff to zero if suffix is longer than max_len
            cutoff = 0
        # Truncate and append the suffix
        truncated_text = validated_text[:cutoff] + suffix
        # Return the truncated result
        return truncated_text


def register_string_tools(mcp: FastMCP, config: ToolConfig) -> None:
    """Register all string manipulation tools with the MCP server."""
    # Create the string service with configured maximum length
    service = StringService(max_length=config.string_max_length)
    # Log the tool registration
    logger.info("Registering string tools with MCP server")

    @mcp.tool()
    def string_operation(operation: str, text: str, extra: str = "") -> str:
        """Perform a string manipulation operation.

        Args:
            operation: The string operation (reverse, count_words, uppercase, lowercase,
                      title_case, count_chars, replace, truncate)
            text: The input text to operate on
            extra: Extra parameter (replacement text for 'replace', or max length for 'truncate')

        Returns:
            The operation result as a string
        """
        # Log the incoming string operation request
        logger.info("String tool called: %s on text of length %d", operation, len(text))
        try:
            # Create a validator for the operation
            validator = InputValidator()
            # Define the list of valid string operations
            valid_operations = [
                "reverse", "count_words", "uppercase", "lowercase",
                "title_case", "count_chars", "replace", "truncate",
            ]
            # Validate that the operation is allowed
            validated_op = validator.validate_operation(operation, valid_operations)
            # Route to the appropriate string method
            if validated_op == "reverse":
                # Execute string reversal
                result = service.reverse(text)
            elif validated_op == "count_words":
                # Execute word counting
                result = str(service.count_words(text))
            elif validated_op == "uppercase":
                # Execute uppercase conversion
                result = service.to_uppercase(text)
            elif validated_op == "lowercase":
                # Execute lowercase conversion
                result = service.to_lowercase(text)
            elif validated_op == "title_case":
                # Execute title case conversion
                result = service.to_title_case(text)
            elif validated_op == "count_chars":
                # Execute character counting
                counts = service.count_characters(text)
                # Format the dictionary as a readable string
                result = str(counts)
            elif validated_op == "replace":
                # Split extra parameter into old and new parts
                parts = extra.split("|", 1)
                # Validate that both parts are provided
                if len(parts) != 2:
                    # Return error for malformed extra parameter
                    return "Error: 'extra' must be 'old_text|new_text' for replace operation"
                # Execute text replacement with old and new parts
                result = service.replace_text(text, parts[0], parts[1])
            elif validated_op == "truncate":
                # Parse the max length from the extra parameter
                try:
                    # Convert extra parameter to integer for truncation length
                    max_len = int(extra) if extra else 50
                except ValueError:
                    # Default to 50 if extra is not a valid integer
                    max_len = 50
                # Execute text truncation
                result = service.truncate(text, max_len)
            else:
                # This branch should never be reached due to validation
                raise ToolExecutionError(
                    message=f"Unhandled operation: {validated_op}",
                    tool_name="string_utils",
                )
            # Log the successful operation result
            logger.info("String tool result length: %d", len(str(result)))
            # Return the formatted result
            return f"Result: {result}"
        except (ToolExecutionError, ValidationError) as error:
            # Log the expected error at warning level
            logger.warning("String tool error: %s", str(error))
            # Return the error message to the caller
            return f"Error: {error.message}"
        except Exception as error:
            # Log unexpected errors at error level
            logger.error("Unexpected string tool error: %s", str(error))
            # Return a generic error message for unexpected failures
            return f"Error: An unexpected error occurred: {str(error)}"
