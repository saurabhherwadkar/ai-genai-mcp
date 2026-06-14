# =============================================================================
# Unit Tests for String Service
# =============================================================================
# Tests all string manipulation operations, edge cases with empty strings,
# maximum length validation, and character counting accuracy.

import pytest  # Testing framework

from src.server.tools.string_utils import StringService  # String service
from src.utils.exceptions import ValidationError  # Validation error


class TestStringReverse:
    """Test the string reversal operation."""

    def test_normal_string(self, string_service: StringService) -> None:
        """Test reversing a normal string."""
        # Reverse a simple string
        result = string_service.reverse("hello")
        # Verify the result
        assert result == "olleh"

    def test_palindrome(self, string_service: StringService) -> None:
        """Test reversing a palindrome."""
        # Reverse a palindrome
        result = string_service.reverse("racecar")
        # Verify it's the same
        assert result == "racecar"

    def test_single_character(self, string_service: StringService) -> None:
        """Test reversing a single character."""
        # Reverse a single character
        result = string_service.reverse("a")
        # Verify it's unchanged
        assert result == "a"

    def test_with_spaces(self, string_service: StringService) -> None:
        """Test reversing a string with spaces."""
        # Reverse a string with spaces
        result = string_service.reverse("hello world")
        # Verify spaces are in correct positions
        assert result == "dlrow olleh"


class TestStringCountWords:
    """Test the word counting operation."""

    def test_normal_sentence(self, string_service: StringService) -> None:
        """Test counting words in a normal sentence."""
        # Count words in a sentence
        result = string_service.count_words("the quick brown fox")
        # Verify the count
        assert result == 4

    def test_single_word(self, string_service: StringService) -> None:
        """Test counting a single word."""
        # Count words in a single word
        result = string_service.count_words("hello")
        # Verify the count
        assert result == 1

    def test_multiple_spaces(self, string_service: StringService) -> None:
        """Test counting words with multiple spaces between them."""
        # Count words with extra spaces
        result = string_service.count_words("hello   world   test")
        # Verify spaces don't create extra words
        assert result == 3

    def test_empty_string(self, string_service: StringService) -> None:
        """Test counting words in an empty string."""
        # Count words in empty string
        result = string_service.count_words("")
        # Verify zero words
        assert result == 0


class TestStringUppercase:
    """Test the uppercase conversion operation."""

    def test_lowercase_input(self, string_service: StringService) -> None:
        """Test converting lowercase to uppercase."""
        # Convert to uppercase
        result = string_service.to_uppercase("hello world")
        # Verify the result
        assert result == "HELLO WORLD"

    def test_mixed_case(self, string_service: StringService) -> None:
        """Test converting mixed case to uppercase."""
        # Convert mixed case
        result = string_service.to_uppercase("Hello World")
        # Verify all uppercase
        assert result == "HELLO WORLD"

    def test_already_uppercase(self, string_service: StringService) -> None:
        """Test that already uppercase string is unchanged."""
        # Convert already uppercase
        result = string_service.to_uppercase("HELLO")
        # Verify unchanged
        assert result == "HELLO"


class TestStringLowercase:
    """Test the lowercase conversion operation."""

    def test_uppercase_input(self, string_service: StringService) -> None:
        """Test converting uppercase to lowercase."""
        # Convert to lowercase
        result = string_service.to_lowercase("HELLO WORLD")
        # Verify the result
        assert result == "hello world"

    def test_mixed_case(self, string_service: StringService) -> None:
        """Test converting mixed case to lowercase."""
        # Convert mixed case
        result = string_service.to_lowercase("Hello World")
        # Verify all lowercase
        assert result == "hello world"


class TestStringTitleCase:
    """Test the title case conversion operation."""

    def test_lowercase_input(self, string_service: StringService) -> None:
        """Test converting lowercase to title case."""
        # Convert to title case
        result = string_service.to_title_case("hello world")
        # Verify the result
        assert result == "Hello World"

    def test_all_uppercase(self, string_service: StringService) -> None:
        """Test converting all uppercase to title case."""
        # Convert uppercase to title case
        result = string_service.to_title_case("HELLO WORLD")
        # Verify the result
        assert result == "Hello World"


class TestStringCountCharacters:
    """Test the character counting operation."""

    def test_mixed_content(self, string_service: StringService) -> None:
        """Test counting characters in mixed content."""
        # Count characters in a mixed string
        result = string_service.count_characters("abc 123")
        # Verify total count
        assert result["total"] == 7
        # Verify letter count
        assert result["letters"] == 3
        # Verify digit count
        assert result["digits"] == 3
        # Verify space count
        assert result["spaces"] == 1

    def test_only_letters(self, string_service: StringService) -> None:
        """Test counting characters in an all-letter string."""
        # Count characters in letters only
        result = string_service.count_characters("hello")
        # Verify total
        assert result["total"] == 5
        # Verify all are letters
        assert result["letters"] == 5
        # Verify no digits
        assert result["digits"] == 0
        # Verify no spaces
        assert result["spaces"] == 0

    def test_empty_string(self, string_service: StringService) -> None:
        """Test counting characters in an empty string."""
        # Count characters in empty string
        result = string_service.count_characters("")
        # Verify all counts are zero
        assert result["total"] == 0


class TestStringReplace:
    """Test the text replacement operation."""

    def test_simple_replacement(self, string_service: StringService) -> None:
        """Test a simple text replacement."""
        # Replace a word
        result = string_service.replace_text("hello world", "world", "python")
        # Verify the replacement
        assert result == "hello python"

    def test_multiple_occurrences(self, string_service: StringService) -> None:
        """Test replacing multiple occurrences."""
        # Replace all occurrences
        result = string_service.replace_text("aaa bbb aaa", "aaa", "ccc")
        # Verify all replacements
        assert result == "ccc bbb ccc"

    def test_no_match(self, string_service: StringService) -> None:
        """Test replacement when pattern not found."""
        # Replace with no match
        result = string_service.replace_text("hello world", "xyz", "abc")
        # Verify string is unchanged
        assert result == "hello world"


class TestStringTruncate:
    """Test the text truncation operation."""

    def test_long_string(self, string_service: StringService) -> None:
        """Test truncating a long string."""
        # Truncate a long string
        result = string_service.truncate("hello world", 8)
        # Verify truncation with suffix
        assert result == "hello..."
        # Verify length is within limit
        assert len(result) <= 8

    def test_short_string_unchanged(self, string_service: StringService) -> None:
        """Test that a short string is not truncated."""
        # Truncate a string shorter than limit
        result = string_service.truncate("hi", 10)
        # Verify unchanged
        assert result == "hi"

    def test_custom_suffix(self, string_service: StringService) -> None:
        """Test truncation with a custom suffix."""
        # Truncate with custom suffix
        result = string_service.truncate("hello world", 9, suffix="--")
        # Verify custom suffix is used
        assert result.endswith("--")


class TestStringValidation:
    """Test input validation in the string service."""

    def test_exceeds_max_length(self) -> None:
        """Test that strings exceeding max length are rejected."""
        # Create service with very low limit
        service = StringService(max_length=5)
        # Attempt operation with oversized input
        with pytest.raises(ValidationError):
            # String longer than 5 characters
            service.reverse("too long string")

    def test_non_string_input(self) -> None:
        """Test that non-string input is rejected."""
        # Create a service
        service = StringService(max_length=100)
        # Attempt operation with non-string input
        with pytest.raises(ValidationError):
            # Pass integer instead of string
            service.reverse(12345)  # type: ignore
