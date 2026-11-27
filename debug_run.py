import os
import sys
sys.path.insert(0, '.')
from functions.run_python_file import run_python_file

working_directory = "."
file_path = "rate_limiter.py"
sandbox_subdir = "sandbox"

working_dir_abs = os.path.realpath(working_directory)
sandbox_dir = os.path.realpath(os.path.join(working_dir_abs, sandbox_subdir))
target_path = os.path.realpath(os.path.join(working_dir_abs, file_path))

print(f"working_dir_abs: {working_dir_abs}")
print(f"sandbox_dir: {sandbox_dir}")
print(f"target_path: {target_path}")

try:
    is_within_sandbox = os.path.commonpath([sandbox_dir, target_path]) == sandbox_dir
except ValueError:
    is_within_sandbox = False

print(f"is_within_sandbox: {is_within_sandbox}")

result = run_python_file(working_directory, file_path, [])
print("Result:", result)