# =============================================================================
# Unit Tests for Summarization Prompt Builder
# =============================================================================
# Tests prompt construction, style handling, length constraints,
# input validation, and message formatting.

import pytest  # Testing framework

from src.server.prompts.summarization import (
    SUMMARIZATION_STYLES,  # Available styles
    SummarizationPromptBuilder,  # Prompt builder
)
from src.utils.exceptions import ValidationError  # Validation error


class TestSummarizationPromptBuilder:
    """Test the summarization prompt builder functionality."""

    def setup_method(self) -> None:
        """Set up test fixtures before each test method."""
        # Create a prompt builder instance for testing
        self.builder = SummarizationPromptBuilder()

    def test_builds_two_messages(self) -> None:
        """Test that build_prompt returns system and user messages."""
        # Build a summarization prompt
        messages = self.builder.build_prompt(text="Some text to summarize.")
        # Verify two messages are returned
        assert len(messages) == 2
        # Verify first is system message
        assert messages[0]["role"] == "system"
        # Verify second is user message
        assert messages[1]["role"] == "user"

    def test_text_in_user_message(self) -> None:
        """Test that the input text appears in the user message."""
        # Build a prompt with specific text
        messages = self.builder.build_prompt(text="Important information here.")
        # Verify the text is in the user message
        assert "Important information here." in messages[1]["content"]

    def test_max_length_in_system_message(self) -> None:
        """Test that max_length constraint appears in system message."""
        # Build a prompt with specific max length
        messages = self.builder.build_prompt(text="Some text.", max_length=150)
        # Verify the max length is mentioned
        assert "150" in messages[0]["content"]

    def test_concise_style(self) -> None:
        """Test that concise style applies bullet-point instruction."""
        # Build a prompt with concise style
        messages = self.builder.build_prompt(text="Text.", style="concise")
        # Verify bullet-point instruction is present
        assert "bullet" in messages[0]["content"].lower()

    def test_detailed_style(self) -> None:
        """Test that detailed style applies paragraph instruction."""
        # Build a prompt with detailed style
        messages = self.builder.build_prompt(text="Text.", style="detailed")
        # Verify paragraph instruction is present
        assert "paragraph" in messages[0]["content"].lower()

    def test_executive_style(self) -> None:
        """Test that executive style applies decision-maker instruction."""
        # Build a prompt with executive style
        messages = self.builder.build_prompt(text="Text.", style="executive")
        # Verify executive instruction is present
        assert "executive" in messages[0]["content"].lower() or "decision" in messages[0]["content"].lower()

    def test_technical_style(self) -> None:
        """Test that technical style applies technical instruction."""
        # Build a prompt with technical style
        messages = self.builder.build_prompt(text="Text.", style="technical")
        # Verify technical instruction is present
        assert "technical" in messages[0]["content"].lower()

    def test_casual_style(self) -> None:
        """Test that casual style applies informal instruction."""
        # Build a prompt with casual style
        messages = self.builder.build_prompt(text="Text.", style="casual")
        # Verify informal instruction is present
        assert "informal" in messages[0]["content"].lower() or "conversational" in messages[0]["content"].lower()

    def test_invalid_style_defaults_to_concise(self) -> None:
        """Test that invalid style defaults to concise."""
        # Build a prompt with invalid style
        messages = self.builder.build_prompt(text="Text.", style="nonexistent")
        # Verify it falls back to concise (bullet points)
        assert "bullet" in messages[0]["content"].lower()

    def test_text_too_long(self) -> None:
        """Test that very long text raises ValidationError."""
        # Create text exceeding 100000 character limit
        long_text = "word " * 25000
        # Attempt to build prompt with oversized text
        with pytest.raises(ValidationError):
            # Text exceeds maximum length
            self.builder.build_prompt(text=long_text)

    def test_max_length_below_minimum(self) -> None:
        """Test that max_length below minimum raises ValidationError."""
        # Attempt with max_length below 10
        with pytest.raises(ValidationError):
            # max_length must be at least 10
            self.builder.build_prompt(text="Text.", max_length=5)

    def test_max_length_above_maximum(self) -> None:
        """Test that max_length above maximum raises ValidationError."""
        # Attempt with max_length above 5000
        with pytest.raises(ValidationError):
            # max_length must be at most 5000
            self.builder.build_prompt(text="Text.", max_length=6000)

    def test_factual_accuracy_instruction(self) -> None:
        """Test that factual accuracy instruction is included."""
        # Build a prompt
        messages = self.builder.build_prompt(text="Text.")
        # Verify accuracy instruction is present
        assert "accuracy" in messages[0]["content"].lower() or "factual" in messages[0]["content"].lower()

    def test_no_additional_info_instruction(self) -> None:
        """Test that instruction to not add info is included."""
        # Build a prompt
        messages = self.builder.build_prompt(text="Text.")
        # Verify the no-addition instruction
        assert "not" in messages[0]["content"].lower() and "add" in messages[0]["content"].lower()


class TestSummarizationStyles:
    """Test the summarization styles list."""

    def test_concise_in_list(self) -> None:
        """Test that concise style is available."""
        # Verify concise is in the list
        assert "concise" in SUMMARIZATION_STYLES

    def test_detailed_in_list(self) -> None:
        """Test that detailed style is available."""
        # Verify detailed is in the list
        assert "detailed" in SUMMARIZATION_STYLES

    def test_executive_in_list(self) -> None:
        """Test that executive style is available."""
        # Verify executive is in the list
        assert "executive" in SUMMARIZATION_STYLES

    def test_multiple_styles_available(self) -> None:
        """Test that multiple styles are available."""
        # Verify at least 3 styles
        assert len(SUMMARIZATION_STYLES) >= 3
