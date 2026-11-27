"""Tests for get_files_info function."""

import os
import tempfile
from pathlib import Path

from functions.get_files_info import get_files_info


def test_get_files_info_basic(temp_working_dir):
    """Test listing files in a directory."""
    # Create some test files
    (Path(temp_working_dir) / "file1.txt").write_text("content1")
    (Path(temp_working_dir) / "file2.py").write_text("print('hello')")
    (Path(temp_working_dir) / "subdir").mkdir()

    result = get_files_info(temp_working_dir, ".")

    assert "file1.txt" in result
    assert "file2.py" in result
    assert "subdir" in result
    assert "is_dir=True" in result
    assert "is_dir=False" in result


def test_get_files_info_subdirectory(temp_working_dir):
    """Test listing files in a subdirectory."""
    subdir = Path(temp_working_dir) / "subdir"
    subdir.mkdir()
    (subdir / "nested.txt").write_text("nested content")

    result = get_files_info(temp_working_dir, "subdir")

    assert "nested.txt" in result
    assert "is_dir=False" in result


def test_get_files_info_outside_working_dir(temp_working_dir):
    """Test that accessing outside working directory fails."""
    with tempfile.TemporaryDirectory() as outside_dir:
        (Path(outside_dir) / "secret.txt").write_text("secret")

        result = get_files_info(temp_working_dir, f"../{os.path.basename(outside_dir)}")

        assert "Error" in result
        assert "outside the permitted working directory" in result


def test_get_files_info_not_a_directory(temp_working_dir):
    """Test that accessing a file as directory fails."""
    file_path = Path(temp_working_dir) / "file.txt"
    file_path.write_text("content")

    result = get_files_info(temp_working_dir, "file.txt")

    assert "Error" in result
    assert "is not a directory" in result