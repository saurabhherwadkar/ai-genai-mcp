# =============================================================================
# Unit Tests for System Information Service
# =============================================================================
# Tests platform info, Python runtime info, memory usage,
# disk usage, and CPU information retrieval.


from src.server.resources.system_info import SystemInfoService  # System info service


class TestPlatformInfo:
    """Test the platform information retrieval."""

    def test_returns_dictionary(self, system_info_service: SystemInfoService) -> None:
        """Test that platform info returns a dictionary."""
        # Get platform information
        result = system_info_service.get_platform_info()
        # Verify it's a dictionary
        assert isinstance(result, dict)

    def test_contains_os_name(self, system_info_service: SystemInfoService) -> None:
        """Test that platform info contains OS name."""
        # Get platform information
        result = system_info_service.get_platform_info()
        # Verify os_name key exists
        assert "os_name" in result
        # Verify os_name is a non-empty string
        assert len(result["os_name"]) > 0

    def test_contains_architecture(self, system_info_service: SystemInfoService) -> None:
        """Test that platform info contains architecture."""
        # Get platform information
        result = system_info_service.get_platform_info()
        # Verify architecture key exists
        assert "architecture" in result

    def test_contains_hostname(self, system_info_service: SystemInfoService) -> None:
        """Test that platform info contains hostname."""
        # Get platform information
        result = system_info_service.get_platform_info()
        # Verify hostname key exists
        assert "hostname" in result

    def test_all_values_are_strings(self, system_info_service: SystemInfoService) -> None:
        """Test that all platform info values are strings."""
        # Get platform information
        result = system_info_service.get_platform_info()
        # Verify all values are strings
        for key, value in result.items():
            # Check each value type
            assert isinstance(value, str), f"Key '{key}' has non-string value"


class TestPythonInfo:
    """Test the Python runtime information retrieval."""

    def test_returns_dictionary(self, system_info_service: SystemInfoService) -> None:
        """Test that Python info returns a dictionary."""
        # Get Python information
        result = system_info_service.get_python_info()
        # Verify it's a dictionary
        assert isinstance(result, dict)

    def test_contains_version(self, system_info_service: SystemInfoService) -> None:
        """Test that Python info contains version."""
        # Get Python information
        result = system_info_service.get_python_info()
        # Verify version key exists
        assert "version" in result
        # Verify version contains a number
        assert "3." in result["version"] or "4." in result["version"]

    def test_contains_implementation(self, system_info_service: SystemInfoService) -> None:
        """Test that Python info contains implementation."""
        # Get Python information
        result = system_info_service.get_python_info()
        # Verify implementation key exists
        assert "implementation" in result
        # Verify it's a known implementation
        assert result["implementation"] in ["CPython", "PyPy", "Jython", "IronPython"]

    def test_contains_executable(self, system_info_service: SystemInfoService) -> None:
        """Test that Python info contains executable path."""
        # Get Python information
        result = system_info_service.get_python_info()
        # Verify executable key exists
        assert "executable" in result
        # Verify path contains python
        assert "python" in result["executable"].lower() or "py" in result["executable"].lower()


class TestMemoryUsage:
    """Test the memory usage information retrieval."""

    def test_returns_dictionary(self, system_info_service: SystemInfoService) -> None:
        """Test that memory info returns a dictionary."""
        # Get memory information
        result = system_info_service.get_memory_usage()
        # Verify it's a dictionary
        assert isinstance(result, dict)

    def test_has_content(self, system_info_service: SystemInfoService) -> None:
        """Test that memory info has at least one field."""
        # Get memory information
        result = system_info_service.get_memory_usage()
        # Verify it has at least one key
        assert len(result) > 0


class TestDiskUsage:
    """Test the disk usage information retrieval."""

    def test_returns_dictionary(self, system_info_service: SystemInfoService) -> None:
        """Test that disk info returns a dictionary."""
        # Get disk information
        result = system_info_service.get_disk_usage()
        # Verify it's a dictionary
        assert isinstance(result, dict)

    def test_has_content(self, system_info_service: SystemInfoService) -> None:
        """Test that disk info has at least one field."""
        # Get disk information
        result = system_info_service.get_disk_usage()
        # Verify it has at least one key
        assert len(result) > 0


class TestCpuInfo:
    """Test the CPU information retrieval."""

    def test_returns_dictionary(self, system_info_service: SystemInfoService) -> None:
        """Test that CPU info returns a dictionary."""
        # Get CPU information
        result = system_info_service.get_cpu_info()
        # Verify it's a dictionary
        assert isinstance(result, dict)

    def test_contains_cpu_count(self, system_info_service: SystemInfoService) -> None:
        """Test that CPU info contains cpu_count."""
        # Get CPU information
        result = system_info_service.get_cpu_info()
        # Verify cpu_count key exists
        assert "cpu_count" in result
        # Verify it's a positive number
        assert result["cpu_count"] > 0

    def test_contains_machine_type(self, system_info_service: SystemInfoService) -> None:
        """Test that CPU info contains machine_type."""
        # Get CPU information
        result = system_info_service.get_cpu_info()
        # Verify machine_type key exists
        assert "machine_type" in result


class TestGetAllInfo:
    """Test the combined system information retrieval."""

    def test_returns_all_sections(self, system_info_service: SystemInfoService) -> None:
        """Test that get_all_info returns all expected sections."""
        # Get all system information
        result = system_info_service.get_all_info()
        # Verify all sections exist
        assert "platform" in result
        # Check Python section
        assert "python" in result
        # Check memory section
        assert "memory" in result
        # Check disk section
        assert "disk" in result
        # Check CPU section
        assert "cpu" in result

    def test_platform_section_is_dict(self, system_info_service: SystemInfoService) -> None:
        """Test that each section is a dictionary."""
        # Get all system information
        result = system_info_service.get_all_info()
        # Verify platform section is a dict
        assert isinstance(result["platform"], dict)
        # Verify python section is a dict
        assert isinstance(result["python"], dict)
