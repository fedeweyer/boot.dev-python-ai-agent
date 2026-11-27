"""Audit logging for file operations."""

import logging
from pathlib import Path
from typing import Optional

# Create a dedicated audit logger
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)

# Create file handler if not already configured
if not audit_logger.handlers:
    # Log to a file in the working directory
    log_file = Path("audit.log")
    handler = logging.FileHandler(log_file)
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    audit_logger.addHandler(handler)

    # Also log to console for visibility
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    audit_logger.addHandler(console_handler)


def log_file_operation(
    operation: str,
    file_path: str,
    working_directory: str,
    success: bool = True,
    details: Optional[str] = None,
) -> None:
    """
    Log a file operation for audit purposes.

    Args:
        operation: The type of operation (e.g., "WRITE", "DELETE", "READ").
        file_path: The path of the file being operated on.
        working_directory: The working directory context.
        success: Whether the operation succeeded.
        details: Additional details about the operation.
    """
    status = "SUCCESS" if success else "FAILED"
    detail_str = f" | {details}" if details else ""
    audit_logger.info(
        "FILE_OPERATION op=%s path=%s cwd=%s status=%s%s",
        operation,
        file_path,
        working_directory,
        status,
        detail_str,
    )


def log_security_event(event_type: str, details: str) -> None:
    """
    Log a security-related event.

    Args:
        event_type: Type of security event (e.g., "PATH_TRAVERSAL_ATTEMPT").
        details: Details about the event.
    """
    audit_logger.warning("SECURITY_EVENT type=%s details=%s", event_type, details)