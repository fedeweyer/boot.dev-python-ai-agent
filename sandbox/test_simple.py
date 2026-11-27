import sys
sys.path.insert(0, '.')
from functions.grep import grep
print("Import successful")
result = grep(".", "import os")
print(result)