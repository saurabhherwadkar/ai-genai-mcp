# =============================================================================
# Code Review Prompt Module
# =============================================================================
# This module provides code review prompt templates as MCP prompts.
# Builds structured prompts for AI-assisted code review with configurable
# focus areas and language-specific context.

from mcp.server.fastmcp import FastMCP  # MCP server framework
from mcp.types import TextContent  # MCP content type for text messages

from src.utils.exceptions import ValidationError  # Validation error exception
from src.utils.logger import get_logger  # Module-level logger factory
from src.utils.validator import InputValidator  # Input validation utility

# Create a logger instance for this module
logger = get_logger(__name__)

# Supported programming languages for context-specific reviews
SUPPORTED_LANGUAGES: list[str] = [
    "python",  # Python language
    "javascript",  # JavaScript language
    "typescript",  # TypeScript language
    "java",  # Java language
    "go",  # Go language
    "rust",  # Rust language
    "c",  # C language
    "cpp",  # C++ language
    "csharp",  # C# language
    "ruby",  # Ruby language
    "generic",  # Generic/unknown language
]

# Available review focus areas
FOCUS_AREAS: list[str] = [
    "security",  # Security vulnerability analysis
    "performance",  # Performance optimization review
    "readability",  # Code readability assessment
    "best_practices",  # Coding best practices adherence
    "error_handling",  # Error handling completeness
    "testing",  # Test coverage and quality
]


class CodeReviewPromptBuilder:
    """Builds structured prompts for AI-powered code review."""

    def __init__(self) -> None:
        """Initialize the code review prompt builder."""
        # Create a validator instance for input checking
        self._validator = InputValidator()
        # Log the builder initialization
        logger.info("CodeReviewPromptBuilder initialized")

    def build_prompt(
        self,
        code: str,
        language: str = "generic",
        focus_areas: list[str] | None = None,
    ) -> list[dict[str, str]]:
        """Build a complete code review prompt with system and user messages."""
        # Validate the code input length (max 50000 characters)
        self._validator.validate_string_length(code, 50000, "code")
        # Normalize the language to lowercase
        normalized_language = language.lower().strip()
        # Validate the language is supported or default to generic
        if normalized_language not in SUPPORTED_LANGUAGES:
            # Default to generic if language is not recognized
            normalized_language = "generic"
        # Validate and filter focus areas if provided
        validated_focus = self._validate_focus_areas(focus_areas)
        # Build the system context message
        system_message = self._get_system_context(normalized_language, validated_focus)
        # Build the user message containing the code
        user_message = self._get_user_message(code, normalized_language)
        # Log the prompt construction
        logger.info(
            "Code review prompt built: language=%s, focus_areas=%s",
            normalized_language,
            validated_focus,
        )
        # Return the structured message list
        return [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ]

    def _validate_focus_areas(self, focus_areas: list[str] | None) -> list[str]:
        """Validate the requested focus areas against the allowed list."""
        # Return default focus areas if none specified
        if not focus_areas:
            # Use all available focus areas as default
            return FOCUS_AREAS.copy()
        # Filter to only valid focus areas
        validated = [area for area in focus_areas if area.lower() in FOCUS_AREAS]
        # Return filtered list or all areas if none were valid
        if not validated:
            # Fallback to all focus areas
            return FOCUS_AREAS.copy()
        # Return the validated focus areas
        return validated

    def _get_system_context(self, language: str, focus_areas: list[str]) -> str:
        """Generate the system context message for the code review prompt."""
        # Build the focus areas instruction string
        focus_instruction = self._format_focus_areas(focus_areas)
        # Build the language-specific context
        language_context = self._get_language_context(language)
        # Compose the complete system message
        system_prompt = (
            "You are an expert code reviewer. "
            f"You are reviewing {language} code. "
            f"{language_context} "
            f"Focus your review on the following areas: {focus_instruction}. "
            "Provide specific, actionable feedback with line references where applicable. "
            "Rate the overall code quality on a scale of 1-10. "
            "Structure your review as: Summary, Issues Found, Suggestions, Rating."
        )
        # Return the assembled system prompt
        return system_prompt

    def _get_language_context(self, language: str) -> str:
        """Get language-specific review context and best practices."""
        # Dictionary of language-specific review guidance
        language_contexts: dict[str, str] = {
            "python": "Apply PEP 8 standards, check for type hints, and verify Pythonic patterns.",
            "javascript": "Check for modern ES6+ patterns, proper async handling, and type safety.",
            "typescript": "Verify type annotations, interface usage, and strict mode compliance.",
            "java": "Review for proper OOP patterns, null safety, and resource management.",
            "go": "Check for idiomatic Go patterns, error handling, and goroutine safety.",
            "rust": "Verify ownership patterns, lifetime annotations, and unsafe block usage.",
            "c": "Check for memory safety, buffer overflows, and proper resource cleanup.",
            "cpp": "Review RAII patterns, smart pointer usage, and exception safety.",
            "csharp": "Verify async/await patterns, LINQ usage, and nullable reference types.",
            "ruby": "Check for Ruby idioms, proper method visibility, and block usage.",
            "generic": "Apply general software engineering best practices.",
        }
        # Return the context for the specified language
        return language_contexts.get(language, language_contexts["generic"])

    def _format_focus_areas(self, areas: list[str]) -> str:
        """Format the focus areas list into a readable instruction string."""
        # Join the areas with commas for the prompt
        formatted = ", ".join(areas)
        # Return the formatted string
        return formatted

    def _get_user_message(self, code: str, language: str) -> str:
        """Build the user message containing the code to review."""
        # Compose the user message with the code block
        user_message = (
            f"Please review the following {language} code:\n\n"
            f"```{language}\n"
            f"{code}\n"
            f"```"
        )
        # Return the formatted user message
        return user_message


def register_code_review_prompts(mcp: FastMCP) -> None:
    """Register code review prompt templates with the MCP server."""
    # Create the prompt builder instance
    builder = CodeReviewPromptBuilder()
    # Log the prompt registration
    logger.info("Registering code review prompts with MCP server")

    @mcp.prompt()
    def code_review(code: str, language: str = "generic", focus_areas: str = "") -> list[TextContent]:
        """Generate a code review prompt for AI-assisted review.

        Args:
            code: The source code to review
            language: Programming language (python, javascript, typescript, java, go, rust, etc.)
            focus_areas: Comma-separated focus areas (security, performance, readability, etc.)

        Returns:
            Structured prompt messages for code review
        """
        # Log the prompt generation request
        logger.info("Code review prompt requested: language=%s", language)
        try:
            # Parse the comma-separated focus areas into a list
            areas = [a.strip() for a in focus_areas.split(",") if a.strip()] if focus_areas else None
            # Build the structured prompt messages
            messages = builder.build_prompt(code=code, language=language, focus_areas=areas)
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
            logger.warning("Code review prompt error: %s", str(error))
            # Return error as a single text content
            return [TextContent(type="text", text=f"Error: {error.message}")]
        except Exception as error:
            # Log unexpected errors
            logger.error("Unexpected code review prompt error: %s", str(error))
            # Return generic error message
            return [TextContent(type="text", text=f"Error: {str(error)}")]
