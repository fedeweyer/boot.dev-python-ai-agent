import os

working_dir_abs = os.path.realpath('.')
sandbox_subdir = 'sandbox'
sandbox_dir = os.path.realpath(os.path.join(working_dir_abs, sandbox_subdir))
print("sandbox_dir:", sandbox_dir)

file_path = 'rate_limiter.py'
target_path = os.path.realpath(os.path.join(working_dir_abs, file_path))
print("target_path:", target_path)

common = os.path.commonpath([sandbox_dir, target_path])
print("commonpath:", common)
print("is_within_sandbox:", common == sandbox_dir)