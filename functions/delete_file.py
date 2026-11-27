from functions._utils import validate_file, format_error
from functions.audit import log_file_operation

schema_delete_file = {
    "type": "function",
    "function": {
        "name": "delete_file",
        "description": "Deletes a file in the working directory with validation checks.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to delete. Path is relative to the working directory.",
                },
            },
        },
    },
}


def delete_file(working_directory: str, file_path: str) -> str:
    try:
        target_path = validate_file(working_directory, file_path)

        # Delete the file
        target_path.unlink()
        result = f'Successfully deleted "{file_path}"'
        print(f'File deleted: {file_path}')
        log_file_operation("DELETE", file_path, working_directory, success=True)
        return result

    except OSError as e:
        result = f"Error: failed to delete file - {e}"
        print(result)
        log_file_operation("DELETE", file_path, working_directory, success=False, details=str(e))
        return result
    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        log_file_operation("DELETE", file_path, working_directory, success=False, details=str(exc))
        return error_msg