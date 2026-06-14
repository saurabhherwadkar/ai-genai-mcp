# =============================================================================
# Integration Tests for Client-Server Communication
# =============================================================================
# Tests the full lifecycle of MCP client-server interaction over stdio
# transport, including tool calls, resource reads, and prompt retrieval.

import sys  # System path for Python executable

import pytest  # Testing framework
from mcp import ClientSession  # MCP client session
from mcp.client.stdio import (
    StdioServerParameters,  # Server params
    stdio_client,  # Stdio client
)


@pytest.mark.integration
class TestClientServerIntegration:
    """Integration tests for full client-server communication."""

    @pytest.fixture
    def server_params(self) -> StdioServerParameters:
        """Create server parameters for the test server."""
        # Get the Python executable path
        python_path = sys.executable
        # Create parameters to launch the server
        params = StdioServerParameters(
            command=python_path,
            args=["-m", "src.server.main"],
        )
        # Return the server parameters
        return params

    @pytest.mark.asyncio
    async def test_server_initialization(self, server_params: StdioServerParameters) -> None:
        """Test that the server initializes successfully via stdio."""
        # Connect to the server using stdio transport
        async with stdio_client(server_params) as (read, write):
            # Create a client session
            async with ClientSession(read, write) as session:
                # Initialize the MCP protocol
                await session.initialize()
                # If we reach here, initialization succeeded
                assert True

    @pytest.mark.asyncio
    async def test_list_tools(self, server_params: StdioServerParameters) -> None:
        """Test listing all available tools from the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # List available tools
                result = await session.list_tools()
                # Verify at least one tool exists
                assert len(result.tools) > 0
                # Get tool names
                tool_names = [t.name for t in result.tools]
                # Verify calculator tool is registered
                assert "calculate" in tool_names
                # Verify string tool is registered
                assert "string_operation" in tool_names
                # Verify weather tool is registered
                assert "get_weather" in tool_names

    @pytest.mark.asyncio
    async def test_call_calculator_tool(self, server_params: StdioServerParameters) -> None:
        """Test calling the calculator tool through the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # Call the calculator tool with addition
                result = await session.call_tool(
                    "calculate",
                    {"operation": "add", "a": 5.0, "b": 3.0},
                )
                # Verify result contains the answer
                assert result.content is not None
                # Extract text content
                text = result.content[0].text
                # Verify the result contains "8"
                assert "8" in text

    @pytest.mark.asyncio
    async def test_call_string_tool(self, server_params: StdioServerParameters) -> None:
        """Test calling the string operation tool through the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # Call the string tool with reverse operation
                result = await session.call_tool(
                    "string_operation",
                    {"operation": "reverse", "text": "hello"},
                )
                # Verify result contains the answer
                assert result.content is not None
                # Extract text content
                text = result.content[0].text
                # Verify the result contains the reversed string
                assert "olleh" in text

    @pytest.mark.asyncio
    async def test_call_weather_tool(self, server_params: StdioServerParameters) -> None:
        """Test calling the weather tool through the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # Call the weather tool
                result = await session.call_tool(
                    "get_weather",
                    {"city": "London", "forecast_days": 0},
                )
                # Verify result contains weather data
                assert result.content is not None
                # Extract text content
                text = result.content[0].text
                # Verify London appears in the result
                assert "London" in text

    @pytest.mark.asyncio
    async def test_list_resources(self, server_params: StdioServerParameters) -> None:
        """Test listing available resources from the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # List available resources
                result = await session.list_resources()
                # Verify at least one resource exists
                assert len(result.resources) > 0

    @pytest.mark.asyncio
    async def test_list_prompts(self, server_params: StdioServerParameters) -> None:
        """Test listing available prompts from the server."""
        # Connect to the server
        async with stdio_client(server_params) as (read, write):
            # Create and initialize session
            async with ClientSession(read, write) as session:
                # Initialize the protocol
                await session.initialize()
                # List available prompts
                result = await session.list_prompts()
                # Verify at least one prompt exists
                assert len(result.prompts) > 0
                # Get prompt names
                prompt_names = [p.name for p in result.prompts]
                # Verify code review prompt is registered
                assert "code_review" in prompt_names
                # Verify summarization prompt is registered
                assert "summarize_text" in prompt_names
