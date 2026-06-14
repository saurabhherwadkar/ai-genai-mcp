# =============================================================================
# Unit Tests for Input Validator
# =============================================================================
# Tests string validation, numeric range checks, file path security,
# sanitization, operation validation, and payload size limits.

from pathlib import Path  # Path handling

import pytest  # Testing framework

from src.utils.exceptions import (
    SecurityError,  # Security error
    ValidationError,  # Validation error
)
from src.utils.validator import InputValidator  # Input validator


class TestValidateStringLength:
    """Test the string length validation method."""

    def test_valid_string(self, validator: InputValidator) -> None:
        """Test that a valid string passes validation."""
        # Validate a string within the limit
        result = validator.validate_string_length("hello", 10, "name")
        # Verify the string is returned unchanged
        assert result == "hello"

    def test_exact_limit(self, validator: InputValidator) -> None:
        """Test that a string at exactly the limit passes."""
        # Create a string exactly at the limit
        result = validator.validate_string_length("12345", 5, "field")
        # Verify it passes
        assert result == "12345"

    def test_exceeds_limit(self, validator: InputValidator) -> None:
        """Test that a string exceeding the limit raises ValidationError."""
        # Attempt to validate an oversized string
        with pytest.raises(ValidationError):
            # String of 11 chars with limit of 10
            validator.validate_string_length("12345678901", 10, "field")

    def test_non_string_input(self, validator: InputValidator) -> None:
        """Test that non-string input raises ValidationError."""
        # Attempt to validate a non-string value
        with pytest.raises(ValidationError):
            # Pass an integer instead of string
            validator.validate_string_length(123, 10, "field")  # type: ignore

    def test_empty_string(self, validator: InputValidator) -> None:
        """Test that an empty string passes validation."""
        # Validate an empty string
        result = validator.validate_string_length("", 10, "field")
        # Verify it passes
        assert result == ""


class TestValidateNumericRange:
    """Test the numeric range validation method."""

    def test_valid_number(self, validator: InputValidator) -> None:
        """Test that a valid number passes validation."""
        # Validate a number within range
        result = validator.validate_numeric_range(5.0, 0, 10, "value")
        # Verify the value is returned as float
        assert result == 5.0

    def test_at_minimum(self, validator: InputValidator) -> None:
        """Test that value at minimum passes."""
        # Validate a number at the minimum boundary
        result = validator.validate_numeric_range(0, 0, 100, "value")
        # Verify it passes
        assert result == 0.0

    def test_at_maximum(self, validator: InputValidator) -> None:
        """Test that value at maximum passes."""
        # Validate a number at the maximum boundary
        result = validator.validate_numeric_range(100, 0, 100, "value")
        # Verify it passes
        assert result == 100.0

    def test_below_minimum(self, validator: InputValidator) -> None:
        """Test that value below minimum raises ValidationError."""
        # Attempt to validate a below-minimum value
        with pytest.raises(ValidationError):
            # Value is -1, minimum is 0
            validator.validate_numeric_range(-1, 0, 100, "value")

    def test_above_maximum(self, validator: InputValidator) -> None:
        """Test that value above maximum raises ValidationError."""
        # Attempt to validate an above-maximum value
        with pytest.raises(ValidationError):
            # Value is 101, maximum is 100
            validator.validate_numeric_range(101, 0, 100, "value")

    def test_non_numeric_input(self, validator: InputValidator) -> None:
        """Test that non-numeric input raises ValidationError."""
        # Attempt to validate a string as a number
        with pytest.raises(ValidationError):
            # Pass a string instead of number
            validator.validate_numeric_range("five", 0, 10, "value")  # type: ignore

    def test_integer_input(self, validator: InputValidator) -> None:
        """Test that integer input is accepted and returned as float."""
        # Validate an integer value
        result = validator.validate_numeric_range(5, 0, 10, "value")
        # Verify it's returned as float
        assert result == 5.0
        # Verify the type is float
        assert isinstance(result, float)


class TestValidateFilePath:
    """Test the file path validation method."""

    def test_valid_path(self, validator: InputValidator, tmp_path: Path) -> None:
        """Test that a valid file path passes validation."""
        # Create a test file in the base directory
        test_file = tmp_path / "test.txt"
        # Write content to create the file
        test_file.write_text("test", encoding="utf-8")
        # Validate the path
        result = validator.validate_file_path("test.txt", tmp_path, [".txt"])
        # Verify the result is a resolved path
        assert result == test_file.resolve()

    def test_path_traversal_attack(self, validator: InputValidator, tmp_path: Path) -> None:
        """Test that path traversal is blocked."""
        # Attempt path traversal with ../
        with pytest.raises(SecurityError):
            # Try to escape the base directory
            validator.validate_file_path("../../etc/passwd", tmp_path, [".txt"])

    def test_null_byte_injection(self, validator: InputValidator, tmp_path: Path) -> None:
        """Test that null byte injection is blocked."""
        # Attempt null byte injection
        with pytest.raises(SecurityError):
            # Try to inject null byte
            validator.validate_file_path("test.txt\x00.jpg", tmp_path, [".txt"])

    def test_disallowed_extension(self, validator: InputValidator, tmp_path: Path) -> None:
        """Test that disallowed file extensions are rejected."""
        # Create a file with disallowed extension
        (tmp_path / "script.exe").write_text("bad", encoding="utf-8")
        # Attempt to access a disallowed extension
        with pytest.raises(ValidationError):
            # .exe is not in the allowed list
            validator.validate_file_path("script.exe", tmp_path, [".txt", ".json"])

    def test_directory_escape_via_symlink(self, validator: InputValidator, tmp_path: Path) -> None:
        """Test that directory escape via resolution is blocked."""
        # Attempt to access absolute path outside base
        with pytest.raises(SecurityError):
            # Try path traversal with backslashes
            validator.validate_file_path("..\\..\\windows\\system32", tmp_path, [".txt"])


class TestSanitizeString:
    """Test the string sanitization method."""

    def test_clean_string(self, validator: InputValidator) -> None:
        """Test that a clean string is unchanged."""
        # Sanitize a normal string
        result = validator.sanitize_string("Hello, World!")
        # Verify it's unchanged
        assert result == "Hello, World!"

    def test_null_byte_removal(self, validator: InputValidator) -> None:
        """Test that null bytes are removed."""
        # Sanitize a string with null bytes
        result = validator.sanitize_string("hello\x00world")
        # Verify null byte is removed
        assert result == "helloworld"

    def test_control_char_removal(self, validator: InputValidator) -> None:
        """Test that control characters are removed."""
        # Sanitize a string with control characters
        result = validator.sanitize_string("hello\x01\x02world")
        # Verify control chars are removed
        assert result == "helloworld"

    def test_whitespace_stripping(self, validator: InputValidator) -> None:
        """Test that leading/trailing whitespace is stripped."""
        # Sanitize a string with surrounding whitespace
        result = validator.sanitize_string("  hello  ")
        # Verify whitespace is stripped
        assert result == "hello"

    def test_newline_preserved(self, validator: InputValidator) -> None:
        """Test that newlines are preserved (not control chars)."""
        # Sanitize a string with newlines
        result = validator.sanitize_string("hello\nworld")
        # Verify newline is preserved
        assert "hello\nworld" == result


class TestValidateOperation:
    """Test the operation validation method."""

    def test_valid_operation(self, validator: InputValidator) -> None:
        """Test that a valid operation passes."""
        # Validate a known operation
        result = validator.validate_operation("add", ["add", "subtract", "multiply"])
        # Verify it's returned normalized
        assert result == "add"

    def test_case_insensitive(self, validator: InputValidator) -> None:
        """Test that operation validation is case-insensitive."""
        # Validate with different case
        result = validator.validate_operation("ADD", ["add", "subtract"])
        # Verify it's normalized to lowercase
        assert result == "add"

    def test_invalid_operation(self, validator: InputValidator) -> None:
        """Test that invalid operations are rejected."""
        # Attempt to validate an unknown operation
        with pytest.raises(ValidationError):
            # 'delete' is not in the allowed list
            validator.validate_operation("delete", ["add", "subtract"])

    def test_whitespace_handling(self, validator: InputValidator) -> None:
        """Test that surrounding whitespace is handled."""
        # Validate with whitespace around the operation
        result = validator.validate_operation("  add  ", ["add", "subtract"])
        # Verify whitespace is stripped
        assert result == "add"


class TestValidatePayloadSize:
    """Test the payload size validation method."""

    def test_valid_payload(self, validator: InputValidator) -> None:
        """Test that a valid payload passes."""
        # Create a payload within the limit
        data = b"hello world"
        # Validate the payload
        result = validator.validate_payload_size(data, 1024)
        # Verify the data is returned unchanged
        assert result == data

    def test_oversized_payload(self, validator: InputValidator) -> None:
        """Test that an oversized payload is rejected."""
        # Create a payload exceeding the limit
        data = b"x" * 2048
        # Attempt to validate oversized payload
        with pytest.raises(ValidationError):
            # 2048 bytes exceeds 1024 limit
            validator.validate_payload_size(data, 1024)

    def test_exact_limit(self, validator: InputValidator) -> None:
        """Test that payload at exact limit passes."""
        # Create a payload at exactly the limit
        data = b"x" * 1024
        # Validate at the exact limit
        result = validator.validate_payload_size(data, 1024)
        # Verify it passes
        assert result == data
