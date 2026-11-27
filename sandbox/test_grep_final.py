import sys
import os
sys.path.insert(0, '..')
from functions.grep import grep

# Test basic search
result = grep("..", "import os")
print("Test 1 - Search for 'import os' in ..:")
print(result)