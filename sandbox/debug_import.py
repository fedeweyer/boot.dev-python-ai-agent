import sys
import os
print("Current working directory:", os.getcwd())
print("Current sys.path:", sys.path)
print("Files in current dir:", os.listdir('.'))
print("Files in parent dir:", os.listdir('..'))
sys.path.insert(0, '..')
print("After inserting '..'")
try:
    from functions.grep import grep
    print("Import successful")
except Exception as e:
    print("Import failed:", e)
    import traceback
    traceback.print_exc()