import sys
import os
sys.path.insert(0, '..')
from functions.grep import grep

# Test the original error case
result = grep(".", "cwd")
print("Test - Search for 'cwd' in .:")
print(result)