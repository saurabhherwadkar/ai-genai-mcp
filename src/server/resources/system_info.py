# =============================================================================
# System Information Resource Module
# =============================================================================
# This module provides system information as MCP resources.
# Exposes platform, Python version, memory, disk, and CPU details.
# Business logic is in SystemInfoService; MCP registration is separate.

import json  # JSON serialization for structured output
import os  # Operating system interface functions
import platform  # Platform identification utilities
import sys  # System-specific parameters and functions

from mcp.server.fastmcp import FastMCP  # MCP server framework

from src.utils.logger import get_logger  # Module-level logger factory

# Create a logger instance for this module
logger = get_logger(__name__)


class SystemInfoService:
    """Provides system information retrieval for monitoring and diagnostics."""

    def get_platform_info(self) -> dict[str, str]:
        """Get information about the operating system and platform."""
        # Get the operating system name
        os_name = platform.system()
        # Get the OS release version
        os_release = platform.release()
        # Get the OS version string
        os_version = platform.version()
        # Get the machine architecture type
        architecture = platform.machine()
        # Get the platform identifier string
        platform_id = platform.platform()
        # Get the hostname of the machine
        hostname = platform.node()
        # Build and return the platform information dictionary
        return {
            "os_name": os_name,
            "os_release": os_release,
            "os_version": os_version,
            "architecture": architecture,
            "platform": platform_id,
            "hostname": hostname,
        }

    def get_python_info(self) -> dict[str, str]:
        """Get information about the Python runtime environment."""
        # Get the Python version string
        python_version = sys.version
        # Get the Python implementation name
        implementation = platform.python_implementation()
        # Get the Python compiler information
        compiler = platform.python_compiler()
        # Get the Python executable path
        executable_path = sys.executable
        # Get the Python build information
        build_info = platform.python_build()
        # Build and return the Python information dictionary
        return {
            "version": python_version,
            "implementation": implementation,
            "compiler": compiler,
            "executable": executable_path,
            "build_number": build_info[0],
            "build_date": build_info[1],
        }

    def get_memory_usage(self) -> dict[str, int | str]:
        """Get current process memory usage information."""
        try:
            # Attempt to get memory info using os module
            # Get the process ID
            pid = os.getpid()
            # Try to read memory from /proc on Linux systems
            proc_status_path = f"/proc/{pid}/status"
            # Check if proc filesystem is available
            if os.path.exists(proc_status_path):
                # Read the proc status file for memory information
                with open(proc_status_path, "r", encoding="utf-8") as proc_file:
                    # Read all lines from the status file
                    status_lines = proc_file.readlines()
                # Initialize memory values dictionary
                memory_info: dict[str, int | str] = {}
                # Parse each line for memory-related fields
                for line in status_lines:
                    # Check for VmRSS (resident set size) field
                    if line.startswith("VmRSS:"):
                        # Extract the value and store it
                        memory_info["resident_kb"] = int(line.split()[1])
                    # Check for VmSize (virtual memory size) field
                    elif line.startswith("VmSize:"):
                        # Extract the value and store it
                        memory_info["virtual_kb"] = int(line.split()[1])
                # Return the parsed memory information
                return memory_info
            # Fallback for non-Linux systems
            return {"note": "Detailed memory info not available on this platform"}
        except (OSError, ValueError) as error:
            # Log the error when memory info cannot be retrieved
            logger.debug("Could not retrieve memory info: %s", str(error))
            # Return an error indication
            return {"error": f"Cannot retrieve memory info: {str(error)}"}

    def get_disk_usage(self) -> dict[str, int | str]:
        """Get disk usage information for the current working directory."""
        try:
            # Get disk usage statistics for the current directory
            disk_stats = os.statvfs(".") if hasattr(os, "statvfs") else None
            # Check if statvfs is available (Unix-like systems)
            if disk_stats:
                # Calculate total disk space in bytes
                total_bytes = disk_stats.f_blocks * disk_stats.f_frsize
                # Calculate free disk space in bytes
                free_bytes = disk_stats.f_bfree * disk_stats.f_frsize
                # Calculate used disk space in bytes
                used_bytes = total_bytes - free_bytes
                # Build and return the disk usage dictionary
                return {
                    "total_bytes": total_bytes,
                    "free_bytes": free_bytes,
                    "used_bytes": used_bytes,
                    "usage_percent": round((used_bytes / total_bytes) * 100, 1) if total_bytes > 0 else 0,
                }
            # Fallback for Windows systems where statvfs is not available
            return {"note": "Disk usage info requires platform-specific implementation"}
        except (OSError, ZeroDivisionError) as error:
            # Log the error when disk info cannot be retrieved
            logger.debug("Could not retrieve disk info: %s", str(error))
            # Return an error indication
            return {"error": f"Cannot retrieve disk info: {str(error)}"}

    def get_cpu_info(self) -> dict[str, str | int]:
        """Get CPU information for the system."""
        # Get the number of logical CPU cores
        cpu_count = os.cpu_count() or 0
        # Get the processor architecture description
        processor = platform.processor()
        # Get the machine type for CPU architecture
        machine_type = platform.machine()
        # Build and return the CPU information dictionary
        return {
            "cpu_count": cpu_count,
            "processor": processor,
            "machine_type": machine_type,
        }

    def get_all_info(self) -> dict[str, object]:
        """Get all system information in a single combined response."""
        # Collect platform information
        platform_info = self.get_platform_info()
        # Collect Python runtime information
        python_info = self.get_python_info()
        # Collect memory usage information
        memory_info = self.get_memory_usage()
        # Collect disk usage information
        disk_info = self.get_disk_usage()
        # Collect CPU information
        cpu_info = self.get_cpu_info()
        # Combine all information into a single dictionary
        return {
            "platform": platform_info,
            "python": python_info,
            "memory": memory_info,
            "disk": disk_info,
            "cpu": cpu_info,
        }


def register_system_resources(mcp: FastMCP) -> None:
    """Register system information resources with the MCP server."""
    # Create the system info service instance
    service = SystemInfoService()
    # Log the resource registration
    logger.info("Registering system info resources with MCP server")

    @mcp.resource("system://info")
    def system_info() -> str:
        """Get comprehensive system information.

        Returns:
            JSON object containing platform, Python, memory, disk, and CPU info
        """
        # Log the system info resource access
        logger.info("System info resource accessed")
        try:
            # Get all system information from the service
            all_info = service.get_all_info()
            # Serialize the information as formatted JSON
            return json.dumps(all_info, indent=2, default=str)
        except Exception as error:
            # Log unexpected errors at error level
            logger.error("Error retrieving system info: %s", str(error))
            # Return error as JSON
            return json.dumps({"error": str(error)})

    @mcp.resource("system://platform")
    def platform_info() -> str:
        """Get platform and OS information only.

        Returns:
            JSON object containing platform details
        """
        # Log the platform info resource access
        logger.debug("Platform info resource accessed")
        try:
            # Get platform information from the service
            info = service.get_platform_info()
            # Serialize as formatted JSON
            return json.dumps(info, indent=2)
        except Exception as error:
            # Log and return error
            logger.error("Error retrieving platform info: %s", str(error))
            # Return error as JSON
            return json.dumps({"error": str(error)})
