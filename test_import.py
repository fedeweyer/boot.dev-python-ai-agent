import sys
sys.path.insert(0, '.')
from functions.run_python_file import run_python_file

result = run_python_file(".", "rate_limiter.py", [])
print("Result:", result)