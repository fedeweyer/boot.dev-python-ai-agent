import os
from functions._utils import validate_directory, format_error

schema_grep = {
    "type": "function",
    "function": {
        "name": "grep",
        "description": "Searches for files containing a text pattern in a directory, similar to grep command.",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to search in, relative to the working directory (default is the working directory itself)",
                },
                "pattern": {
                    "type": "string",
                    "description": "Text pattern to search for",
                },
                "file_extension": {
                    "type": "string",
                    "description": "Optional. Only search files with this extension (e.g., .py, .txt)",
                },
            },
            "required": ["pattern"],
        },
    },
}


def grep(
    working_directory: str,
    pattern: str,
    directory: str = ".",
    file_extension: str | None = None,
) -> str:
    try:
        target_dir = validate_directory(working_directory, directory)

        if not pattern:
            result = "Error: No search pattern provided"
            print(result)
            return result

        matches = []
        for root, dirs, files in os.walk(target_dir):
            for file in files:
                if file_extension and not file.endswith(file_extension):
                    continue
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r", errors="ignore") as f:
                        for line_num, line in enumerate(f, 1):
                            if pattern in line:
                                rel_path = os.path.relpath(file_path, os.path.realpath(working_directory))
                                matches.append(f"{rel_path}:{line_num}: {line.rstrip()}")
                except (UnicodeDecodeError, PermissionError, OSError):
                    # Skip binary files or files with permission issues
                    continue

        if not matches:
            result = "No matches found"
        else:
            result = "\n".join(matches)

        print(f"Grep search completed in: {directory}")
        return result

    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        return error_msg