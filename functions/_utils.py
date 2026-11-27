"""Common utilities for function implementations."""

import os
from pathlib import Path
from typing import Optional


class FunctionError(Exception):
    """Base exception for function errors."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class PathValidationError(FunctionError):
    """Raised when a path is outside the permitted working directory."""

    pass


class NotADirectoryError(FunctionError):
    """Raised when a path is not a directory."""

    pass


class NotAFileError(FunctionError):
    """Raised when a path is not a regular file."""

    pass


def validate_path(working_directory: str, target_path: str) -> Path:
    """
    Validate and resolve a path within the working directory.

    Args:
        working_directory: The base working directory.
        target_path: The target path relative to working_directory.

    Returns:
        Resolved Path object.

    Raises:
        PathValidationError: If the target path is outside the working directory.
    """
    work_dir = Path(working_directory).resolve()
    target = (work_dir / target_path).resolve()

    try:
        target.relative_to(work_dir)
    except ValueError:
        raise PathValidationError(
            f'Cannot access "{target_path}" as it is outside the permitted working directory'
        )

    return target


def validate_directory(working_directory: str, directory: str) -> Path:
    """
    Validate that a path exists and is a directory within the working directory.

    Args:
        working_directory: The base working directory.
        directory: The directory path relative to working_directory.

    Returns:
        Resolved Path object for the directory.

    Raises:
        PathValidationError: If the path is outside the working directory.
        NotADirectoryError: If the path is not a directory.
    """
    target = validate_path(working_directory, directory)
    if not target.is_dir():
        raise NotADirectoryError(f'"{directory}" is not a directory')
    return target


def validate_file(working_directory: str, file_path: str) -> Path:
    """
    Validate that a path exists and is a regular file within the working directory.

    Args:
        working_directory: The base working directory.
        file_path: The file path relative to working_directory.

    Returns:
        Resolved Path object for the file.

    Raises:
        PathValidationError: If the path is outside the working directory.
        NotAFileError: If the path is not a regular file.
    """
    target = validate_path(working_directory, file_path)
    if not target.is_file():
        raise NotAFileError(f'"{file_path}" does not exist or is not a regular file')
    return target


def format_error(error: Exception) -> str:
    """Format an exception as a standardized error message."""
    if isinstance(error, FunctionError):
        return f"Error: {error.message}"
    return f"Error: {type(error).__name__}: {error}"