# =============================================================================
# Unit Tests for Code Review Prompt Builder
# =============================================================================
# Tests prompt construction, language context, focus area handling,
# input validation, and message formatting.

import pytest  # Testing framework

from src.server.prompts.code_review import (
    FOCUS_AREAS,  # Available focus areas
    SUPPORTED_LANGUAGES,  # Supported languages
    CodeReviewPromptBuilder,  # Prompt builder
)
from src.utils.exceptions import ValidationError  # Validation error


class TestCodeReviewPromptBuilder:
    """Test the code review prompt builder functionality."""

    def setup_method(self) -> None:
        """Set up test fixtures before each test method."""
        # Create a prompt builder instance for testing
        self.builder = CodeReviewPromptBuilder()

    def test_builds_two_messages(self) -> None:
        """Test that build_prompt returns system and user messages."""
        # Build a prompt
        messages = self.builder.build_prompt(code="x = 1", language="python")
        # Verify two messages are returned
        assert len(messages) == 2
        # Verify first is system message
        assert messages[0]["role"] == "system"
        # Verify second is user message
        assert messages[1]["role"] == "user"

    def test_code_in_user_message(self) -> None:
        """Test that the code appears in the user message."""
        # Build a prompt with specific code
        messages = self.builder.build_prompt(code="def hello(): pass", language="python")
        # Verify the code is in the user message
        assert "def hello(): pass" in messages[1]["content"]

    def test_language_in_system_message(self) -> None:
        """Test that the language is mentioned in the system message."""
        # Build a prompt for Python
        messages = self.builder.build_prompt(code="x = 1", language="python")
        # Verify python is mentioned in system message
        assert "python" in messages[0]["content"].lower()

    def test_python_language_context(self) -> None:
        """Test that Python-specific context is included."""
        # Build a prompt for Python
        messages = self.builder.build_prompt(code="x = 1", language="python")
        # Verify PEP 8 is mentioned for Python reviews
        assert "PEP 8" in messages[0]["content"]

    def test_javascript_language_context(self) -> None:
        """Test that JavaScript-specific context is included."""
        # Build a prompt for JavaScript
        messages = self.builder.build_prompt(code="const x = 1;", language="javascript")
        # Verify ES6 is mentioned for JS reviews
        assert "ES6" in messages[0]["content"]

    def test_unknown_language_defaults_to_generic(self) -> None:
        """Test that unknown languages default to generic context."""
        # Build a prompt for an unknown language
        messages = self.builder.build_prompt(code="x = 1", language="brainfuck")
        # Verify generic practices are mentioned
        assert "general" in messages[0]["content"].lower() or "best practices" in messages[0]["content"].lower()

    def test_custom_focus_areas(self) -> None:
        """Test that custom focus areas are used."""
        # Build a prompt with specific focus areas
        messages = self.builder.build_prompt(
            code="x = 1",
            language="python",
            focus_areas=["security", "performance"],
        )
        # Verify security is mentioned
        assert "security" in messages[0]["content"]
        # Verify performance is mentioned
        assert "performance" in messages[0]["content"]

    def test_invalid_focus_areas_fall_back_to_all(self) -> None:
        """Test that invalid focus areas fall back to all areas."""
        # Build a prompt with invalid focus areas
        messages = self.builder.build_prompt(
            code="x = 1",
            language="python",
            focus_areas=["invalid_area"],
        )
        # Verify some focus area is mentioned (fell back to defaults)
        assert "security" in messages[0]["content"] or "performance" in messages[0]["content"]

    def test_empty_focus_areas_uses_all(self) -> None:
        """Test that empty focus areas list uses all areas."""
        # Build a prompt with empty focus areas
        messages = self.builder.build_prompt(code="x = 1", language="python", focus_areas=[])
        # Verify default areas are used
        assert len(messages[0]["content"]) > 50

    def test_code_in_code_block(self) -> None:
        """Test that code is wrapped in a code block."""
        # Build a prompt
        messages = self.builder.build_prompt(code="x = 1", language="python")
        # Verify code block markers are present
        assert "```python" in messages[1]["content"]
        # Verify closing code block
        assert "```" in messages[1]["content"]

    def test_code_length_validation(self) -> None:
        """Test that very long code raises ValidationError."""
        # Create code exceeding the 50000 character limit
        long_code = "x = 1\n" * 10000
        # Attempt to build prompt with oversized code
        with pytest.raises(ValidationError):
            # Code exceeds maximum length
            self.builder.build_prompt(code=long_code, language="python")

    def test_case_insensitive_language(self) -> None:
        """Test that language matching is case-insensitive."""
        # Build a prompt with uppercase language
        messages = self.builder.build_prompt(code="x = 1", language="PYTHON")
        # Verify PEP 8 context is still applied
        assert "PEP 8" in messages[0]["content"]


class TestSupportedLanguages:
    """Test the supported languages list."""

    def test_python_in_list(self) -> None:
        """Test that Python is in supported languages."""
        # Verify Python is supported
        assert "python" in SUPPORTED_LANGUAGES

    def test_generic_in_list(self) -> None:
        """Test that generic fallback is in supported languages."""
        # Verify generic is supported
        assert "generic" in SUPPORTED_LANGUAGES

    def test_multiple_languages_supported(self) -> None:
        """Test that multiple languages are supported."""
        # Verify at least 5 languages are supported
        assert len(SUPPORTED_LANGUAGES) >= 5


class TestFocusAreas:
    """Test the focus areas list."""

    def test_security_in_list(self) -> None:
        """Test that security is a focus area."""
        # Verify security is available
        assert "security" in FOCUS_AREAS

    def test_performance_in_list(self) -> None:
        """Test that performance is a focus area."""
        # Verify performance is available
        assert "performance" in FOCUS_AREAS

    def test_multiple_areas_available(self) -> None:
        """Test that multiple focus areas are available."""
        # Verify at least 4 areas are available
        assert len(FOCUS_AREAS) >= 4
