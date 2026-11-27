"""Shared pytest fixtures."""

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_working_dir():
    """Create a temporary working directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_file(temp_working_dir):
    """Create a sample file in the temp directory."""
    file_path = Path(temp_working_dir) / "sample.txt"
    file_path.write_text("Hello, World!")
    return str(file_path)


@pytest.fixture
def sample_directory(temp_working_dir):
    """Create a sample directory structure in the temp directory."""
    dir_path = Path(temp_working_dir) / "subdir"
    dir_path.mkdir()
    (dir_path / "nested.txt").write_text("Nested file content")
    return str(dir_path)