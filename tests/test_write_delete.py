"""Tests for write_file and delete_file functions."""

import os
import tempfile
from pathlib import Path

from functions.delete_file import delete_file
from functions.write_file import write_file


def test_write_file_basic(temp_working_dir):
    """Test writing a file."""
    result = write_file(temp_working_dir, "test.txt", "Hello, World!")

    assert "Successfully wrote" in result
    assert Path(temp_working_dir, "test.txt").read_text() == "Hello, World!"


def test_write_file_creates_parent_dirs(temp_working_dir):
    """Test that writing creates parent directories."""
    result = write_file(temp_working_dir, "subdir/nested/test.txt", "content")

    assert "Successfully wrote" in result
    assert Path(temp_working_dir, "subdir/nested/test.txt").read_text() == "content"


def test_write_file_outside_working_dir(temp_working_dir):
    """Test that writing outside working directory fails."""
    with tempfile.TemporaryDirectory() as outside_dir:
        result = write_file(temp_working_dir, f"../{os.path.basename(outside_dir)}/test.txt", "content")

        assert "Error" in result
        assert "outside the permitted working directory" in result


def test_write_file_to_directory(temp_working_dir):
    """Test that writing to a directory path fails."""
    subdir = Path(temp_working_dir) / "subdir"
    subdir.mkdir()

    result = write_file(temp_working_dir, "subdir", "content")

    assert "Error" in result
    assert "is a directory" in result


def test_delete_file_basic(temp_working_dir):
    """Test deleting a file."""
    file_path = Path(temp_working_dir) / "test.txt"
    file_path.write_text("content")

    result = delete_file(temp_working_dir, "test.txt")

    assert "Successfully deleted" in result
    assert not file_path.exists()


def test_delete_file_nonexistent(temp_working_dir):
    """Test deleting a nonexistent file."""
    result = delete_file(temp_working_dir, "nonexistent.txt")

    assert "Error" in result
    assert "does not exist" in result


def test_delete_file_outside_working_dir(temp_working_dir):
    """Test that deleting outside working directory fails."""
    with tempfile.TemporaryDirectory() as outside_dir:
        result = delete_file(temp_working_dir, f"../{os.path.basename(outside_dir)}/test.txt")

        assert "Error" in result
        assert "outside the permitted working directory" in result