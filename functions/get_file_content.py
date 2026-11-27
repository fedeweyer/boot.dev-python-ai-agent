from functions._utils import validate_file, format_error

MAX_FILE_CONTENT_CHARS = 10_000


schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Gets the content of a file, limited to 10k characters. Truncation is indicated with a marker if the file exceeds the limit.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path to get content. Path is relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        target_file = validate_file(working_directory, file_path)

        with open(target_file, "r") as f:
            result = f.read(MAX_FILE_CONTENT_CHARS)
            # If there's more content beyond the limit, append a truncation marker
            if f.read(1):
                result += f'[...File "{file_path}" truncated at {MAX_FILE_CONTENT_CHARS} characters]'

        print(f"File read: {file_path}")
        return result

    except Exception as exc:
        error_msg = format_error(exc)
        print(error_msg)
        return error_msg