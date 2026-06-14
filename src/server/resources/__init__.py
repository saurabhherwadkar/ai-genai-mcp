# =============================================================================
# Server Resources Package
# =============================================================================
# This package contains all MCP resource implementations.
# Each resource is in its own module with a register function.

# Re-export registration functions for server assembly
from src.server.resources.file_reader import register_file_resources  # noqa: F401
from src.server.resources.system_info import register_system_resources  # noqa: F401
