import os
from pathlib import Path

from functions._utils import validate_directory, format_error

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        target_dir = validate_directory(working_directory, directory)

        entries: list[str] = []
        for entry in target_dir.iterdir():
            file_size = entry.stat().st_size
            is_dir = entry.is_dir()
            entries.append(f"- {entry.name}: file_size= {file_size} bytes, is_dir={is_dir}")

        result = "\n".join(entries)
        print(f"Listed files in: {directory}")
        return result

    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        return error_msg