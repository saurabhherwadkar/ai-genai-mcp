# =============================================================================
# Unit Tests for File Reader Service
# =============================================================================
# Tests file reading, path validation, size limits, extension filtering,
# directory listing, and security protections.

from pathlib import Path  # Path handling

import pytest  # Testing framework

from src.server.resources.file_reader import FileReaderService  # File reader
from src.utils.exceptions import (
    ResourceAccessError,  # Resource error
    SecurityError,  # Security error
    ValidationError,  # Validation error
)


class TestFileReaderRead:
    """Test the file reading functionality."""

    def test_read_text_file(self, file_reader_service: FileReaderService) -> None:
        """Test reading a plain text file."""
        # Read the test text file
        content = file_reader_service.read_file("test.txt")
        # Verify the content
        assert content == "Hello, World!"

    def test_read_json_file(self, file_reader_service: FileReaderService) -> None:
        """Test reading a JSON file."""
        # Read the test JSON file
        content = file_reader_service.read_file("data.json")
        # Verify the content contains expected data
        assert '"key": "value"' in content

    def test_read_markdown_file(self, file_reader_service: FileReaderService) -> None:
        """Test reading a markdown file."""
        # Read the test markdown file
        content = file_reader_service.read_file("readme.md")
        # Verify the content
        assert "# Test README" in content

    def test_file_not_found(self, file_reader_service: FileReaderService) -> None:
        """Test that reading a missing file raises ResourceAccessError."""
        # Attempt to read a nonexistent file
        with pytest.raises(ResourceAccessError):
            # File does not exist
            file_reader_service.read_file("nonexistent.txt")

    def test_disallowed_extension(self, tmp_path: Path) -> None:
        """Test that disallowed extensions are rejected."""
        # Create service with restricted extensions
        data_dir = tmp_path / "data"
        # Create the directory
        data_dir.mkdir()
        # Create a file with disallowed extension
        (data_dir / "script.py").write_text("print('hi')", encoding="utf-8")
        # Create service allowing only .txt
        service = FileReaderService(
            base_directory=data_dir,
            max_file_size=1048576,
            allowed_extensions=[".txt"],
        )
        # Attempt to read disallowed extension
        with pytest.raises(ValidationError):
            # .py is not in the allowed list
            service.read_file("script.py")


class TestFileReaderSecurity:
    """Test security protections in file reader."""

    def test_path_traversal_blocked(self, file_reader_service: FileReaderService) -> None:
        """Test that path traversal attempts are blocked."""
        # Attempt path traversal
        with pytest.raises(SecurityError):
            # Try to escape the base directory
            file_reader_service.read_file("../../etc/passwd")

    def test_null_byte_blocked(self, file_reader_service: FileReaderService) -> None:
        """Test that null byte injection is blocked."""
        # Attempt null byte injection
        with pytest.raises(SecurityError):
            # Try null byte in path
            file_reader_service.read_file("test.txt\x00.exe")

    def test_backslash_traversal_blocked(self, file_reader_service: FileReaderService) -> None:
        """Test that backslash traversal is blocked."""
        # Attempt backslash traversal
        with pytest.raises(SecurityError):
            # Try backslash traversal
            file_reader_service.read_file("..\\..\\windows\\system32\\config")


class TestFileReaderSizeLimits:
    """Test file size limit enforcement."""

    def test_oversized_file_rejected(self, tmp_path: Path) -> None:
        """Test that files exceeding size limit are rejected."""
        # Create the data directory
        data_dir = tmp_path / "data"
        # Make the directory
        data_dir.mkdir()
        # Create a file that exceeds the size limit
        large_file = data_dir / "large.txt"
        # Write content exceeding the limit (10 bytes limit for test)
        large_file.write_text("x" * 100, encoding="utf-8")
        # Create service with very low size limit
        service = FileReaderService(
            base_directory=data_dir,
            max_file_size=10,
            allowed_extensions=[".txt"],
        )
        # Attempt to read the oversized file
        with pytest.raises(ResourceAccessError):
            # File exceeds 10 byte limit
            service.read_file("large.txt")

    def test_file_at_limit_accepted(self, tmp_path: Path) -> None:
        """Test that a file exactly at the size limit is accepted."""
        # Create the data directory
        data_dir = tmp_path / "data"
        # Make the directory
        data_dir.mkdir()
        # Create a file at exactly the limit
        exact_file = data_dir / "exact.txt"
        # Write exactly 10 bytes
        exact_file.write_text("1234567890", encoding="utf-8")
        # Create service with 10 byte limit
        service = FileReaderService(
            base_directory=data_dir,
            max_file_size=10,
            allowed_extensions=[".txt"],
        )
        # Read the file (should succeed)
        content = service.read_file("exact.txt")
        # Verify content is correct
        assert content == "1234567890"


class TestFileReaderListFiles:
    """Test the file listing functionality."""

    def test_lists_allowed_files(self, file_reader_service: FileReaderService) -> None:
        """Test that listing returns only allowed files."""
        # List available files
        files = file_reader_service.list_available_files()
        # Verify the list contains expected files
        assert "test.txt" in files
        # Check JSON file is listed
        assert "data.json" in files
        # Check markdown file is listed
        assert "readme.md" in files

    def test_list_sorted_alphabetically(self, file_reader_service: FileReaderService) -> None:
        """Test that file list is sorted."""
        # List available files
        files = file_reader_service.list_available_files()
        # Verify the list is sorted
        assert files == sorted(files)

    def test_empty_directory(self, tmp_path: Path) -> None:
        """Test listing files in an empty directory."""
        # Create an empty data directory
        empty_dir = tmp_path / "empty_data"
        # Make the directory
        empty_dir.mkdir()
        # Create service with empty directory
        service = FileReaderService(
            base_directory=empty_dir,
            max_file_size=1048576,
            allowed_extensions=[".txt"],
        )
        # List files
        files = service.list_available_files()
        # Verify empty list
        assert files == []
