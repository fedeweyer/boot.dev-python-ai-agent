import os

from functions._utils import validate_path, format_error
from functions.audit import log_file_operation

schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Writes a new file or overrides an existing one.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to execute. Path is relative to the working directory (default is the working directory itself)",
                },
                "content": {
                    "type": "string",
                    "description": "file content to write",
                },
            },
        },
    },
}


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        target_path = validate_path(working_directory, file_path)

        # Check if target is a directory
        if target_path.is_dir():
            result = f'Error: Cannot write to "{file_path}" as it is a directory'
            print(result)
            log_file_operation(
                "WRITE",
                file_path,
                working_directory,
                success=False,
                details="Target path is a directory",
            )
            return result

        # Create parent directories if they don't exist
        parent_dir = target_path.parent
        if str(parent_dir) != str(target_path):
            parent_dir.mkdir(parents=True, exist_ok=True)

        # Write the file
        with open(target_path, "w") as f:
            f.write(content)

        result = f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        print(f'File wrote: {file_path}')
        log_file_operation("WRITE", file_path, working_directory, success=True)
        return result

    except OSError as e:
        result = f"Error: failed to write file - {e}"
        print(result)
        log_file_operation("WRITE", file_path, working_directory, success=False, details=str(e))
        return result
    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        log_file_operation("WRITE", file_path, working_directory, success=False, details=str(exc))
        return error_msg