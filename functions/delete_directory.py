import shutil

from functions._utils import validate_directory, format_error
from functions.audit import log_file_operation

schema_delete_directory = {
    "type": "function",
    "function": {
        "name": "delete_directory",
        "description": "Deletes a directory and all its contents in the working directory with validation checks.",
        "parameters": {
            "type": "object",
            "properties": {
                "directory_path": {
                    "type": "string",
                    "description": "Directory path to delete. Path is relative to the working directory.",
                },
            },
        },
    },
}


def delete_directory(working_directory: str, directory_path: str) -> str:
    try:
        target_path = validate_directory(working_directory, directory_path)

        # Delete the directory and all its contents
        shutil.rmtree(target_path)
        result = f'Successfully deleted directory "{directory_path}"'
        print(f'Directory deleted: {directory_path}')
        log_file_operation("DELETE_DIRECTORY", directory_path, working_directory, success=True)
        return result

    except OSError as e:
        result = f"Error: failed to delete directory - {e}"
        print(result)
        log_file_operation("DELETE_DIRECTORY", directory_path, working_directory, success=False, details=str(e))
        return result
    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        log_file_operation("DELETE_DIRECTORY", directory_path, working_directory, success=False, details=str(exc))
        return error_msg