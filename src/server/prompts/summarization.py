# =============================================================================
# Summarization Prompt Module
# =============================================================================
# This module provides text summarization prompt templates as MCP prompts.
# Builds structured prompts for AI-assisted text summarization with
# configurable style and length constraints.

from mcp.server.fastmcp import FastMCP  # MCP server framework
from mcp.types import TextContent  # MCP content type for text messages

from src.utils.exceptions import ValidationError  # Validation error exception
from src.utils.logger import get_logger  # Module-level logger factory
from src.utils.validator import InputValidator  # Input validation utility

# Create a logger instance for this module
logger = get_logger(__name__)

# Available summarization styles
SUMMARIZATION_STYLES: list[str] = [
    "concise",  # Brief bullet-point summary
    "detailed",  # Comprehensive paragraph summary
    "executive",  # High-level executive summary
    "technical",  # Technical-focused summary
    "casual",  # Informal conversational summary
]


class SummarizationPromptBuilder:
    """Builds structured prompts for AI-powered text summarization."""

    def __init__(self) -> None:
        """Initialize the summarization prompt builder."""
        # Create a validator instance for input checking
        self._validator = InputValidator()
        # Log the builder initialization
        logger.info("SummarizationPromptBuilder initialized")

    def build_prompt(
        self,
        text: str,
        max_length: int = 200,
        style: str = "concise",
    ) -> list[dict[str, str]]:
        """Build a complete summarization prompt with system and user messages."""
        # Validate the input text length (max 100000 characters)
        self._validator.validate_string_length(text, 100000, "text")
        # Validate the max_length parameter range
        self._validator.validate_numeric_range(max_length, 10, 5000, "max_length")
        # Normalize and validate the summarization style
        normalized_style = self._validate_style(style)
        # Build the system context message with style instructions
        system_message = self._get_system_context(normalized_style, int(max_length))
        # Build the user message containing the text to summarize
        user_message = self._get_user_message(text)
        # Log the prompt construction
        logger.info(
            "Summarization prompt built: style=%s, max_length=%d",
            normalized_style,
            max_length,
        )
        # Return the structured message list
        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

    def _validate_style(self, style: str) -> str:
        """Validate the summarization style against allowed options."""
        # Normalize the style to lowercase
        normalized = style.lower().strip()
        # Check if the style is in the allowed list
        if normalized not in SUMMARIZATION_STYLES:
            # Log the invalid style and default to concise
            logger.warning("Invalid summarization style '%s', defaulting to 'concise'", style)
            # Return the default style
            return "concise"
        # Return the validated style
        return normalized

    def _get_system_context(self, style: str, max_length: int) -> str:
        """Generate the system context message for the summarization prompt."""
        # Get the style-specific instruction
        style_instruction = self._get_style_instruction(style)
        # Compose the complete system message
        system_prompt = (
            "You are an expert text summarizer. "
            f"{style_instruction} "
            f"Keep the summary under {max_length} words. "
            "Maintain factual accuracy and capture the key points. "
            "Do not add information that is not present in the original text."
        )
        # Return the assembled system prompt
        return system_prompt

    def _get_style_instruction(self, style: str) -> str:
        """Get style-specific summarization instructions."""
        # Dictionary of style-specific instructions
        style_instructions: dict[str, str] = {
            "concise": (
                "Provide a brief, bullet-point summary highlighting only the most "
                "critical information. Use short, direct sentences."
            ),
            "detailed": (
                "Provide a comprehensive paragraph-form summary that covers all major "
                "points and supporting details. Maintain the logical flow."
            ),
            "executive": (
                "Provide a high-level executive summary suitable for decision makers. "
                "Focus on outcomes, impacts, and actionable insights."
            ),
            "technical": (
                "Provide a technical summary preserving technical terms, data points, "
                "and methodology details. Target an expert audience."
            ),
            "casual": (
                "Provide an informal, easy-to-read summary using conversational language. "
                "Make complex ideas accessible to a general audience."
            ),
        }
        # Return the instruction for the specified style
        return style_instructions.get(style, style_instructions["concise"])

    def _get_user_message(self, text: str) -> str:
        """Build the user message containing the text to summarize."""
        # Compose the user message with the source text
        user_message = (
            "Please summarize the following text:\n\n"
            "---\n"
            f"{text}\n"
            "---"
        )
        # Return the formatted user message
        return user_message


def register_summarization_prompts(mcp: FastMCP) -> None:
    """Register summarization prompt templates with the MCP server."""
    # Create the prompt builder instance
    builder = SummarizationPromptBuilder()
    # Log the prompt registration
    logger.info("Registering summarization prompts with MCP server")

    @mcp.prompt()
    def summarize_text(text: str, max_length: int = 200, style: str = "concise") -> list[TextContent]:
        """Generate a text summarization prompt.

        Args:
            text: The text content to summarize
            max_length: Maximum number of words in the summary (default 200)
            style: Summarization style (concise, detailed, executive, technical, casual)

        Returns:
            Structured prompt messages for summarization
        """
        # Log the prompt generation request
        logger.info("Summarization prompt requested: style=%s, max_length=%d", style, max_length)
        try:
            # Build the structured prompt messages
            messages = builder.build_prompt(text=text, max_length=max_length, style=style)
            # Convert to MCP TextContent format
            result = []
            # Iterate through the built messages
            for msg in messages:
                # Create a TextContent object for each message
                result.append(TextContent(type="text", text=f"[{msg['role']}]\n{msg['content']}"))
            # Return the formatted prompt messages
            return result
        except ValidationError as error:
            # Log the validation error
            logger.warning("Summarization prompt error: %s", str(error))
            # Return error as a single text content
            return [TextContent(type="text", text=f"Error: {error.message}")]
        except Exception as error:
            # Log unexpected errors
            logger.error("Unexpected summarization prompt error: %s", str(error))
            # Return generic error message
            return [TextContent(type="text", text=f"Error: {str(error)}")]
