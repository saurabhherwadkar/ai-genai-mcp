# =============================================================================
# Server Prompts Package
# =============================================================================
# This package contains all MCP prompt template implementations.
# Each prompt is in its own module with a register function.

# Re-export registration functions for server assembly
from src.server.prompts.code_review import register_code_review_prompts  # noqa: F401
from src.server.prompts.summarization import register_summarization_prompts  # noqa: F401
