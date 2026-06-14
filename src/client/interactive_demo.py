# =============================================================================
# Interactive Demo Module
# =============================================================================
# This module provides an interactive demonstration of all MCP capabilities.
# It exercises tools, resources, and prompts through the client connection,
# displaying formatted results to demonstrate the full feature set.

from src.client.mcp_client import McpClient  # High-level MCP client
from src.utils.logger import get_logger  # Module-level logger factory

# Create a logger instance for this module
logger = get_logger(__name__)

# Separator line for visual formatting of output sections
SECTION_SEPARATOR = "=" * 60


class InteractiveDemo:
    """Demonstrates all MCP server capabilities through the client."""

    def __init__(self, client: McpClient) -> None:
        """Initialize the demo with a connected MCP client."""
        # Store the client reference for making MCP calls
        self._client = client
        # Log the demo initialization
        logger.info("InteractiveDemo initialized")

    async def run(self) -> None:
        """Run the complete interactive demonstration."""
        # Print the demo header
        self._print_header("MCP Python Demo - Full Feature Demonstration")
        # Demonstrate all available tools
        await self.demonstrate_tools()
        # Demonstrate all available resources
        await self.demonstrate_resources()
        # Demonstrate all available prompts
        await self.demonstrate_prompts()
        # Print the demo completion message
        self._print_header("Demo Complete")
        # Log the demo completion
        logger.info("Interactive demo completed successfully")

    async def demonstrate_tools(self) -> None:
        """Demonstrate all registered MCP tools."""
        # Print the tools section header
        self._print_section_header("TOOLS DEMONSTRATION")
        # List all available tools
        tools = await self._client.list_tools()
        # Print the number of available tools
        print(f"\nAvailable tools ({len(tools)}):")
        # Display each tool's information
        for tool in tools:
            # Print tool name and description
            print(f"  - {tool['name']}: {tool.get('description', 'No description')[:80]}")
        # Demonstrate the calculator tool
        print(f"\n{SECTION_SEPARATOR}")
        print("Calculator Tool Examples:")
        print(f"{SECTION_SEPARATOR}")
        # Perform addition
        result = await self._client.call_tool("calculate", {"operation": "add", "a": 15.5, "b": 4.5})
        # Print the addition result
        print(f"  add(15.5, 4.5) = {result}")
        # Perform multiplication
        result = await self._client.call_tool("calculate", {"operation": "multiply", "a": 7, "b": 8})
        # Print the multiplication result
        print(f"  multiply(7, 8) = {result}")
        # Perform division
        result = await self._client.call_tool("calculate", {"operation": "divide", "a": 100, "b": 3})
        # Print the division result
        print(f"  divide(100, 3) = {result}")
        # Perform square root
        result = await self._client.call_tool("calculate", {"operation": "sqrt", "a": 144})
        # Print the square root result
        print(f"  sqrt(144) = {result}")
        # Perform power calculation
        result = await self._client.call_tool("calculate", {"operation": "power", "a": 2, "b": 10})
        # Print the power result
        print(f"  power(2, 10) = {result}")
        # Test error handling with division by zero
        result = await self._client.call_tool("calculate", {"operation": "divide", "a": 5, "b": 0})
        # Print the error result
        print(f"  divide(5, 0) = {result}")
        # Demonstrate the string tool
        print(f"\n{SECTION_SEPARATOR}")
        print("String Tool Examples:")
        print(f"{SECTION_SEPARATOR}")
        # Perform string reversal
        result = await self._client.call_tool(
            "string_operation",
            {"operation": "reverse", "text": "Hello, MCP World!"},
        )
        # Print the reversal result
        print(f"  reverse('Hello, MCP World!') = {result}")
        # Perform word count
        result = await self._client.call_tool(
            "string_operation",
            {"operation": "count_words", "text": "The quick brown fox jumps over the lazy dog"},
        )
        # Print the word count result
        print(f"  count_words('The quick brown...') = {result}")
        # Perform uppercase conversion
        result = await self._client.call_tool(
            "string_operation",
            {"operation": "uppercase", "text": "hello world"},
        )
        # Print the uppercase result
        print(f"  uppercase('hello world') = {result}")
        # Perform character counting
        result = await self._client.call_tool(
            "string_operation",
            {"operation": "count_chars", "text": "abc 123 xyz"},
        )
        # Print the character count result
        print(f"  count_chars('abc 123 xyz') = {result}")
        # Demonstrate the weather tool
        print(f"\n{SECTION_SEPARATOR}")
        print("Weather Tool Examples:")
        print(f"{SECTION_SEPARATOR}")
        # Get current weather for a city
        result = await self._client.call_tool("get_weather", {"city": "London", "forecast_days": 0})
        # Print the current weather result
        print(f"  Current weather London: {result}")
        # Get a 3-day forecast
        result = await self._client.call_tool("get_weather", {"city": "Tokyo", "forecast_days": 3})
        # Print the forecast result
        print(f"  3-day forecast Tokyo:\n{result}")
        # Log tools demonstration completion
        logger.info("Tools demonstration completed")

    async def demonstrate_resources(self) -> None:
        """Demonstrate all registered MCP resources."""
        # Print the resources section header
        self._print_section_header("RESOURCES DEMONSTRATION")
        # List all available resources
        resources = await self._client.list_resources()
        # Print the number of available resources
        print(f"\nAvailable resources ({len(resources)}):")
        # Display each resource's information
        for resource in resources:
            # Print resource URI and description
            print(f"  - {resource['uri']}: {resource.get('description', 'No description')[:80]}")
        # Read the system info resource
        print(f"\n{SECTION_SEPARATOR}")
        print("System Information Resource:")
        print(f"{SECTION_SEPARATOR}")
        try:
            # Read the system info resource
            content = await self._client.read_resource("system://info")
            # Print the system information
            print(f"  {content[:500]}")
        except Exception as error:
            # Print error if resource read fails
            print(f"  Error reading system info: {error}")
        # Read the platform info resource
        print(f"\n{SECTION_SEPARATOR}")
        print("Platform Information Resource:")
        print(f"{SECTION_SEPARATOR}")
        try:
            # Read the platform resource
            content = await self._client.read_resource("system://platform")
            # Print the platform information
            print(f"  {content[:300]}")
        except Exception as error:
            # Print error if resource read fails
            print(f"  Error reading platform info: {error}")
        # Log resources demonstration completion
        logger.info("Resources demonstration completed")

    async def demonstrate_prompts(self) -> None:
        """Demonstrate all registered MCP prompts."""
        # Print the prompts section header
        self._print_section_header("PROMPTS DEMONSTRATION")
        # List all available prompts
        prompts = await self._client.list_prompts()
        # Print the number of available prompts
        print(f"\nAvailable prompts ({len(prompts)}):")
        # Display each prompt's information
        for prompt in prompts:
            # Print prompt name and arguments
            print(f"  - {prompt['name']}: args={prompt.get('arguments', [])}")
        # Demonstrate the code review prompt
        print(f"\n{SECTION_SEPARATOR}")
        print("Code Review Prompt Example:")
        print(f"{SECTION_SEPARATOR}")
        # Sample code for code review
        sample_code = "def add(a, b):\n    return a + b"
        try:
            # Get the code review prompt
            content = await self._client.get_prompt(
                "code_review",
                {"code": sample_code, "language": "python", "focus_areas": "security,readability"},
            )
            # Print the generated prompt (truncated for display)
            print(f"  Generated prompt preview:\n  {content[:400]}")
        except Exception as error:
            # Print error if prompt retrieval fails
            print(f"  Error getting code review prompt: {error}")
        # Demonstrate the summarization prompt
        print(f"\n{SECTION_SEPARATOR}")
        print("Summarization Prompt Example:")
        print(f"{SECTION_SEPARATOR}")
        # Sample text for summarization
        sample_text = (
            "The Model Context Protocol (MCP) is an open protocol that standardizes "
            "how applications provide context to LLMs. It enables seamless integration "
            "between LLM applications and external data sources and tools."
        )
        try:
            # Get the summarization prompt
            content = await self._client.get_prompt(
                "summarize_text",
                {"text": sample_text, "max_length": "100", "style": "concise"},
            )
            # Print the generated prompt (truncated for display)
            print(f"  Generated prompt preview:\n  {content[:400]}")
        except Exception as error:
            # Print error if prompt retrieval fails
            print(f"  Error getting summarization prompt: {error}")
        # Log prompts demonstration completion
        logger.info("Prompts demonstration completed")

    def _print_header(self, title: str) -> None:
        """Print a formatted header for the demo."""
        # Print a blank line for spacing
        print()
        # Print the top separator
        print(SECTION_SEPARATOR)
        # Print the centered title
        print(f"  {title}")
        # Print the bottom separator
        print(SECTION_SEPARATOR)
        # Print a blank line for spacing
        print()

    def _print_section_header(self, title: str) -> None:
        """Print a formatted section header."""
        # Print a blank line for spacing
        print()
        # Print a thin separator
        print("-" * 60)
        # Print the section title
        print(f"  {title}")
        # Print a thin separator
        print("-" * 60)
