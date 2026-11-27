import os

working_directory = "."
file_path = "rate_limiter.py"
sandbox_subdir = "sandbox"

working_dir_abs = os.path.realpath(working_directory)
sandbox_dir = os.path.realpath(os.path.join(working_dir_abs, sandbox_subdir))
print("sandbox_dir:", sandbox_dir)

target_path = os.path.realpath(os.path.join(working_dir_abs, file_path))
print("target_path:", target_path)

try:
    is_within_sandbox = os.path.commonpath([sandbox_dir, target_path]) == sandbox_dir
except ValueError:
    print("ValueError")
    is_within_sandbox = False

print("is_within_sandbox:", is_within_sandbox)
if not is_within_sandbox:
    print("ERROR: outside sandbox")
else:
    print("OK: inside sandbox")