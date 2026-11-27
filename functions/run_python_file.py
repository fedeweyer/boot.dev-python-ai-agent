import os
import subprocess
from typing import Any

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a python script inside a sandboxed subdirectory and provides its stderr and stdout.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Python file path to execute, relative to the working directory. Must be inside the sandbox subdirectory.",
                },
                "args": {
                    "type": "array",
                    "items": "string",
                    "description": "Optional. Script additional arguments, default = None",
                },
                "sandbox_subdir": {
                    "type": "string",
                    "description": "Optional. Subdirectory under working_directory that acts as the sandbox root (default: \"sandbox\").",
                },
            },
            "required": ["file_path"],
        },
    },
}


def run_python_file(
    working_directory: str,
    file_path: str,
    args: list[str] | None = None,
    sandbox_subdir: str = "sandbox",
) -> str:
    try:
        working_dir_abs = os.path.realpath(working_directory)
        sandbox_dir = os.path.realpath(os.path.join(working_dir_abs, sandbox_subdir))

        # Ensure sandbox directory exists
        os.makedirs(sandbox_dir, exist_ok=True)

        target_path = os.path.realpath(os.path.join(working_dir_abs, file_path))

        # Ensure the target file is inside the sandbox directory
        try:
            is_within_sandbox = os.path.commonpath([sandbox_dir, target_path]) == sandbox_dir
        except ValueError:
            result = f'Error: Cannot execute "{file_path}" as it is outside the permitted sandbox directory'
            print(result)
            return result

        if not is_within_sandbox:
            result = f'Error: Cannot execute "{file_path}" as it is outside the permitted sandbox directory "{sandbox_subdir}"'
            print(result)
            return result

        # Check that the path is a regular file
        if not os.path.isfile(target_path):
            result = f'Error: "{file_path}" does not exist or is not a regular file'
            print(result)
            return result

        # Check that the file is a Python file
        if not file_path.endswith(".py"):
            result = f'Error: "{file_path}" is not a Python file'
            print(result)
            return result

        # Build a minimal environment to avoid leaking secrets
        safe_env = {
            k: v
            for k, v in os.environ.items()
            if k not in ("OPENROUTER_API_KEY", "API_KEY", "SECRET_KEY", "PASSWORD", "TOKEN")
        }

        # Execute the Python script inside the sandbox
        command = ["python", target_path]
        if args:
            command.extend(args)

        completed_process = subprocess.run(
            command,
            cwd=sandbox_dir,
            text=True,
            timeout=30,
            capture_output=True,
            env=safe_env,
        )

        # Handle non-zero exit codes
        if completed_process.returncode != 0:
            result = f"Process exited with code {completed_process.returncode}"
        else:
            stdout = completed_process.stdout.strip()
            stderr = completed_process.stderr.strip()

            if stdout or stderr:
                result = f"- STDOUT: {stdout}\n- STDERR: {stderr}"
            else:
                result = "No output produced"

        print(f"Python file executed: {file_path}")
        return result

    except ValueError as e:
        # Handle cases where paths are on different drives (Windows)
        result = f"Error: Invalid path operation - {e}"
        print(result)
        return result
    except Exception as e:
        # Catch any other exceptions
        result = f"Error: executing Python file: {e}"
        print(result)
        return result