# =============================================================================
# Input Validation and Sanitization Module
# =============================================================================
# This module provides security-focused input validation and sanitization.
# It protects against path traversal, injection attacks, and malformed input.
# All external input should pass through these validators before processing.

import re  # Regular expression support for pattern matching
from pathlib import Path  # Object-oriented filesystem path handling

from src.utils.exceptions import (
    SecurityError,  # Security violation exception
    ValidationError,  # Validation failure exception
)
from src.utils.logger import get_logger  # Module-level logger factory

# Create a logger instance for this module
logger = get_logger(__name__)

# Pattern matching dangerous control characters (excluding newline and tab)
CONTROL_CHAR_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# Pattern matching common path traversal sequences
PATH_TRAVERSAL_PATTERN = re.compile(r"\.\.[/\\]")

# Pattern matching null bytes which can bypass security checks
NULL_BYTE_PATTERN = re.compile(r"\x00")


class InputValidator:
    """Validates and sanitizes all external input for security and correctness."""

    def validate_string_length(
        self,
        value: str,
        max_length: int,
        field_name: str,
    ) -> str:
        """Validate that a string does not exceed the maximum allowed length."""
        # Check if the value is actually a string type
        if not isinstance(value, str):
            # Log the type mismatch for debugging
            logger.warning("Non-string value received for field: %s", field_name)
            # Raise a validation error for type mismatch
            raise ValidationError(
                message=f"Expected string for field '{field_name}', got {type(value).__name__}",
                field_name=field_name,
            )
        # Check if the string exceeds the maximum length
        if len(value) > max_length:
            # Log the length violation
            logger.warning("String too long for field '%s': %d > %d", field_name, len(value), max_length)
            # Raise a validation error for the length violation
            raise ValidationError(
                message=f"Field '{field_name}' exceeds maximum length of {max_length}",
                field_name=field_name,
                value=value[:50],
            )
        # Return the validated string unchanged
        return value

    def validate_numeric_range(
        self,
        value: float | int,
        min_val: float,
        max_val: float,
        field_name: str,
    ) -> float:
        """Validate that a numeric value falls within the allowed range."""
        # Check if the value is a numeric type
        if not isinstance(value, (int, float)):
            # Log the type mismatch for debugging
            logger.warning("Non-numeric value received for field: %s", field_name)
            # Raise a validation error for type mismatch
            raise ValidationError(
                message=f"Expected number for field '{field_name}', got {type(value).__name__}",
                field_name=field_name,
            )
        # Check if the value is below the minimum
        if value < min_val:
            # Raise a validation error for below-minimum value
            raise ValidationError(
                message=f"Field '{field_name}' value {value} is below minimum {min_val}",
                field_name=field_name,
            )
        # Check if the value is above the maximum
        if value > max_val:
            # Raise a validation error for above-maximum value
            raise ValidationError(
                message=f"Field '{field_name}' value {value} exceeds maximum {max_val}",
                field_name=field_name,
            )
        # Return the validated numeric value as float
        return float(value)

    def validate_file_path(
        self,
        path: str,
        base_directory: Path,
        allowed_extensions: list[str],
    ) -> Path:
        """Validate a file path for security (no traversal, allowed extension)."""
        # Check for null bytes which could bypass security
        if NULL_BYTE_PATTERN.search(path):
            # Log the security violation attempt
            logger.error("Null byte detected in file path: potential injection attack")
            # Raise a security error for the injection attempt
            raise SecurityError(
                message="Null byte detected in file path",
                violation_type="null_byte_injection",
            )
        # Check for path traversal sequences
        if PATH_TRAVERSAL_PATTERN.search(path):
            # Log the path traversal attempt
            logger.error("Path traversal attempt detected: %s", path[:50])
            # Raise a security error for the traversal attempt
            raise SecurityError(
                message="Path traversal attempt detected",
                violation_type="path_traversal",
            )
        # Resolve the full absolute path by joining with base directory
        resolved_path = (base_directory / path).resolve()
        # Resolve the base directory to its absolute form
        resolved_base = base_directory.resolve()
        # Verify the resolved path is within the base directory
        if not str(resolved_path).startswith(str(resolved_base)):
            # Log the directory escape attempt
            logger.error("Path escapes base directory: %s", str(resolved_path)[:100])
            # Raise a security error for the directory escape
            raise SecurityError(
                message="Path resolves outside the allowed base directory",
                violation_type="directory_escape",
            )
        # Get the file extension from the resolved path
        file_extension = resolved_path.suffix.lower()
        # Check if the file extension is in the allowed list
        if file_extension not in allowed_extensions:
            # Log the disallowed extension
            logger.warning("Disallowed file extension: %s", file_extension)
            # Raise a validation error for the disallowed extension
            raise ValidationError(
                message=f"File extension '{file_extension}' is not allowed",
                field_name="file_extension",
                value=file_extension,
            )
        # Return the validated and resolved path
        return resolved_path

    def sanitize_string(self, value: str) -> str:
        """Remove dangerous characters from a string input."""
        # Remove null bytes from the input
        sanitized = NULL_BYTE_PATTERN.sub("", value)
        # Remove control characters from the input
        sanitized = CONTROL_CHAR_PATTERN.sub("", sanitized)
        # Strip leading and trailing whitespace
        sanitized = sanitized.strip()
        # Return the cleaned string
        return sanitized

    def validate_operation(
        self,
        operation: str,
        allowed_operations: list[str],
    ) -> str:
        """Validate that an operation is in the list of allowed operations."""
        # Normalize the operation to lowercase for comparison
        normalized_operation = operation.lower().strip()
        # Check if the operation is in the allowed list
        if normalized_operation not in allowed_operations:
            # Build the list of valid operations for the error message
            valid_ops = ", ".join(allowed_operations)
            # Log the invalid operation attempt
            logger.warning("Invalid operation attempted: %s", normalized_operation)
            # Raise a validation error for the invalid operation
            raise ValidationError(
                message=f"Operation '{normalized_operation}' is not allowed. Valid: {valid_ops}",
                field_name="operation",
                value=normalized_operation,
            )
        # Return the validated and normalized operation
        return normalized_operation

    def validate_payload_size(self, data: bytes, max_size: int) -> bytes:
        """Validate that a payload does not exceed the maximum allowed size."""
        # Get the actual size of the payload in bytes
        payload_size = len(data)
        # Check if the payload exceeds the maximum size
        if payload_size > max_size:
            # Log the oversized payload
            logger.warning("Payload too large: %d bytes > %d max", payload_size, max_size)
            # Raise a validation error for the oversized payload
            raise ValidationError(
                message=f"Payload size {payload_size} bytes exceeds maximum {max_size} bytes",
                field_name="payload_size",
            )
        # Return the validated payload data
        return data
