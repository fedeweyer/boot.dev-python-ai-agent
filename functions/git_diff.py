import subprocess
import sys
from pathlib import Path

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


def git_diff(working_directory: str = ".") -> str:
    """
    Runs 'git diff' in the given directory and returns the diff output.
    Returns the diff as a string, or an error message.
    """
    try:
        result = subprocess.run(
            ["git", "diff"],
            capture_output=True,
            text=True,
            cwd=working_directory,
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"git diff failed: {e.stderr}"
    except FileNotFoundError:
        return "git command not found. Ensure you are in a Git repository."