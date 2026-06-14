# =============================================================================
# MCP Client Module
# =============================================================================
# This module provides a high-level client wrapper around the MCP SDK's
# ClientSession. It manages connection lifecycle, tool invocation,
# resource reading, and prompt retrieval through a clean interface.

import sys  # System-specific parameters for path resolution
from typing import Any  # Generic type annotation

from mcp import ClientSession  # MCP client session manager
from mcp.client.stdio import (
    StdioServerParameters,  # Stdio connection parameters
    stdio_client,  # Stdio transport client factory
)

from src.config.config_loader import ClientConfig  # Client configuration model
from src.utils.exceptions import (
    ClientConnectionError,  # Connection error exception
    ToolExecutionError,  # Tool execution error
)
from src.utils.logger import get_logger  # Module-level logger factory

# Create a logger instance for this module
logger = get_logger(__name__)


class McpClient:
    """High-level MCP client for connecting to and interacting with MCP servers."""

    def __init__(self, config: ClientConfig) -> None:
        """Initialize the MCP client with connection configuration."""
        # Store the client configuration
        self._config = config
        # Initialize the session reference to None (not connected)
        self._session: ClientSession | None = None
        # Initialize the read stream reference
        self._read_stream: Any = None
        # Initialize the write stream reference
        self._write_stream: Any = None
        # Log the client initialization
        logger.info("McpClient initialized: %s v%s", config.name, config.version)

    @property
    def is_connected(self) -> bool:
        """Check whether the client has an active session."""
        # Return True if a session exists
        return self._session is not None

    def _build_server_command(self) -> list[str]:
        """Build the command to launch the MCP server subprocess."""
        # Get the Python executable path
        python_executable = sys.executable
        # Build the command to run the server module
        command = [python_executable, "-m", "src.server.main"]
        # Log the server command that will be used
        logger.debug("Server command built: %s", " ".join(command))
        # Return the command list
        return command

    def _get_server_params(self) -> StdioServerParameters:
        """Create the server connection parameters for stdio transport."""
        # Build the server launch command
        command_parts = self._build_server_command()
        # Create the stdio server parameters
        params = StdioServerParameters(
            command=command_parts[0],  # The executable
            args=command_parts[1:],  # The arguments
        )
        # Return the server parameters
        return params

    async def connect(self) -> "McpClientContext":
        """Create a connection context manager for the MCP server."""
        # Log the connection attempt
        logger.info("Preparing connection to MCP server via stdio transport")
        # Return a context manager that handles the connection lifecycle
        return McpClientContext(self)

    async def list_tools(self) -> list[dict[str, Any]]:
        """List all available tools on the connected MCP server."""
        # Verify that the client is connected
        self._ensure_connected()
        # Request the tool list from the server
        result = await self._session.list_tools()  # type: ignore[union-attr]
        # Extract tool information into a list of dictionaries
        tools = []
        # Iterate through the returned tool objects
        for tool in result.tools:
            # Build a dictionary with tool metadata
            tool_info = {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema,
            }
            # Add the tool info to the results list
            tools.append(tool_info)
        # Log the number of tools found
        logger.info("Listed %d available tools", len(tools))
        # Return the tool information list
        return tools

    async def call_tool(self, tool_name: str, arguments: dict[str, Any]) -> str:
        """Call a specific tool on the MCP server with the given arguments."""
        # Verify that the client is connected
        self._ensure_connected()
        # Log the tool call
        logger.info("Calling tool: %s with args: %s", tool_name, str(arguments)[:200])
        try:
            # Invoke the tool through the session
            result = await self._session.call_tool(tool_name, arguments)  # type: ignore[union-attr]
            # Extract the text content from the result
            if result.content:
                # Get the first content item's text
                response_text = result.content[0].text if hasattr(result.content[0], "text") else str(result.content[0])
            else:
                # Return empty string for no content
                response_text = ""
            # Log the successful tool call
            logger.info("Tool '%s' returned: %s", tool_name, response_text[:200])
            # Return the response text
            return response_text
        except Exception as error:
            # Log the tool call failure
            logger.error("Tool call failed: %s - %s", tool_name, str(error))
            # Raise a tool execution error
            raise ToolExecutionError(
                message=f"Failed to call tool '{tool_name}': {error}",
                tool_name=tool_name,
            ) from error

    async def list_resources(self) -> list[dict[str, Any]]:
        """List all available resources on the connected MCP server."""
        # Verify that the client is connected
        self._ensure_connected()
        # Request the resource list from the server
        result = await self._session.list_resources()  # type: ignore[union-attr]
        # Extract resource information into a list of dictionaries
        resources = []
        # Iterate through the returned resource objects
        for resource in result.resources:
            # Build a dictionary with resource metadata
            resource_info = {
                "uri": str(resource.uri),
                "name": resource.name,
                "description": resource.description if hasattr(resource, "description") else "",
            }
            # Add the resource info to the results list
            resources.append(resource_info)
        # Log the number of resources found
        logger.info("Listed %d available resources", len(resources))
        # Return the resource information list
        return resources

    async def read_resource(self, uri: str) -> str:
        """Read the content of a specific resource by its URI."""
        # Verify that the client is connected
        self._ensure_connected()
        # Log the resource read request
        logger.info("Reading resource: %s", uri)
        try:
            # Read the resource through the session
            result = await self._session.read_resource(uri)  # type: ignore[union-attr]
            # Extract the text content from the result
            if result.contents:
                # Get the first content item's text
                content = result.contents[0].text if hasattr(result.contents[0], "text") else str(result.contents[0])
            else:
                # Return empty string for no content
                content = ""
            # Log the successful resource read
            logger.info("Resource '%s' content length: %d", uri, len(content))
            # Return the resource content
            return content
        except Exception as error:
            # Log the resource read failure
            logger.error("Resource read failed: %s - %s", uri, str(error))
            # Raise a connection error for resource access failure
            raise ClientConnectionError(
                message=f"Failed to read resource '{uri}': {error}",
                server_url=uri,
            ) from error

    async def list_prompts(self) -> list[dict[str, Any]]:
        """List all available prompts on the connected MCP server."""
        # Verify that the client is connected
        self._ensure_connected()
        # Request the prompt list from the server
        result = await self._session.list_prompts()  # type: ignore[union-attr]
        # Extract prompt information into a list of dictionaries
        prompts = []
        # Iterate through the returned prompt objects
        for prompt in result.prompts:
            # Build a dictionary with prompt metadata
            prompt_info = {
                "name": prompt.name,
                "description": prompt.description if hasattr(prompt, "description") else "",
                "arguments": [arg.name for arg in prompt.arguments] if hasattr(prompt, "arguments") and prompt.arguments else [],
            }
            # Add the prompt info to the results list
            prompts.append(prompt_info)
        # Log the number of prompts found
        logger.info("Listed %d available prompts", len(prompts))
        # Return the prompt information list
        return prompts

    async def get_prompt(self, name: str, arguments: dict[str, str]) -> str:
        """Get a rendered prompt by name with the given arguments."""
        # Verify that the client is connected
        self._ensure_connected()
        # Log the prompt retrieval request
        logger.info("Getting prompt: %s with args: %s", name, str(arguments)[:200])
        try:
            # Request the prompt from the server
            result = await self._session.get_prompt(name, arguments)  # type: ignore[union-attr]
            # Extract the text content from the prompt messages
            if result.messages:
                # Combine all message contents into a single string
                texts = []
                # Iterate through the prompt messages
                for msg in result.messages:
                    # Extract the text from each message content
                    if hasattr(msg.content, "text"):
                        # Append the text content
                        texts.append(msg.content.text)
                    elif isinstance(msg.content, list):
                        # Handle list of content items
                        for item in msg.content:
                            # Check for text attribute
                            if hasattr(item, "text"):
                                # Append the text
                                texts.append(item.text)
                # Join all texts with newlines
                content = "\n\n".join(texts)
            else:
                # Return empty string for no messages
                content = ""
            # Log the successful prompt retrieval
            logger.info("Prompt '%s' content length: %d", name, len(content))
            # Return the prompt content
            return content
        except Exception as error:
            # Log the prompt retrieval failure
            logger.error("Prompt retrieval failed: %s - %s", name, str(error))
            # Raise a connection error for prompt access failure
            raise ClientConnectionError(
                message=f"Failed to get prompt '{name}': {error}",
                server_url=name,
            ) from error

    def _ensure_connected(self) -> None:
        """Verify that the client has an active session, raise error if not."""
        # Check if the session is None
        if self._session is None:
            # Log the connection state error
            logger.error("Client method called without active connection")
            # Raise a connection error
            raise ClientConnectionError(
                message="Client is not connected. Use 'async with client.connect()' first.",
                server_url="N/A",
            )


class McpClientContext:
    """Async context manager for MCP client connections."""

    def __init__(self, client: McpClient) -> None:
        """Initialize the context manager with the client instance."""
        # Store reference to the parent client
        self._client = client
        # Initialize context manager state holders
        self._stdio_context: Any = None
        # Initialize session context holder
        self._session_context: Any = None

    async def __aenter__(self) -> McpClient:
        """Enter the connection context and establish the MCP session."""
        # Log the connection establishment
        logger.info("Establishing MCP connection via stdio transport")
        try:
            # Get the server parameters for stdio connection
            server_params = self._client._get_server_params()
            # Create the stdio client connection
            self._stdio_context = stdio_client(server_params)
            # Enter the stdio context to get read/write streams
            streams = await self._stdio_context.__aenter__()
            # Unpack the read and write streams
            read_stream, write_stream = streams
            # Create the client session with the streams
            self._session_context = ClientSession(read_stream, write_stream)
            # Enter the session context
            session = await self._session_context.__aenter__()
            # Initialize the MCP protocol session
            await session.initialize()
            # Store the session in the client
            self._client._session = session
            # Log successful connection
            logger.info("MCP connection established successfully")
            # Return the connected client
            return self._client
        except Exception as error:
            # Log the connection failure
            logger.error("Failed to establish MCP connection: %s", str(error))
            # Clean up any partially created contexts
            await self._cleanup()
            # Raise a connection error
            raise ClientConnectionError(
                message=f"Connection failed: {error}",
                server_url="stdio",
            ) from error

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit the connection context and clean up resources."""
        # Log the disconnection
        logger.info("Closing MCP connection")
        # Perform cleanup of all contexts
        await self._cleanup()
        # Clear the session reference in the client
        self._client._session = None
        # Log successful disconnection
        logger.info("MCP connection closed")

    async def _cleanup(self) -> None:
        """Clean up connection resources in reverse order."""
        # Close the session context if it was created
        if self._session_context is not None:
            try:
                # Exit the session context
                await self._session_context.__aexit__(None, None, None)
            except Exception as error:
                # Log cleanup errors but don't raise
                logger.debug("Session cleanup error: %s", str(error))
        # Close the stdio context if it was created
        if self._stdio_context is not None:
            try:
                # Exit the stdio context
                await self._stdio_context.__aexit__(None, None, None)
            except Exception as error:
                # Log cleanup errors but don't raise
                logger.debug("Stdio cleanup error: %s", str(error))
