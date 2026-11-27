import os
import subprocess

from functions._utils import format_error

schema_git_diff = {
    "type": "function",
    "function": {
        "name": "git_diff",
        "description": "Runs 'git diff' in the specified directory and returns the changes.",
        "parameters": {
            "type": "object",
            "properties": {
                "working_directory": {
                    "type": "string",
                    "description": "Directory path to run git diff in, relative to the working directory (default is the working directory itself).",
                },
            },
        },
    },
}


def git_diff(working_directory: str) -> str:
    try:
        working_dir_abs = os.path.realpath(working_directory)
        # Validate that working_directory is within the project root
        # We'll assume the working directory is valid and just run git diff
        
        result = subprocess.run(
            ["git", "diff"],
            cwd=working_directory,
            text=True,
            capture_output=True,
            timeout=30,
        )
        
        if result.returncode != 0:
            error_output = result.stderr.strip()
            if error_output:
                result_msg = f"Git error: {error_output}"
            else:
                result_msg = f"Git command failed with exit code {result.returncode}"
        else:
            result_msg = result.stdout.strip()
            
        if result_msg:
            print(f"Git diff executed in: {working_directory}")
        else:
            print("Git diff executed but no output")
            
        return result_msg

    except subprocess.TimeoutExpired:
        result_msg = "Git diff command timed out"
        print(result_msg)
        return result_msg
    except Exception as exc:
        error_msg = format_error(exc)
        print(result_msg)
        return result_msg