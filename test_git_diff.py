# Test for git_diff
from functions.git_diff import git_diff

# Run git diff in the current working directory (the repo root)
result = git_diff(".")
print("git diff output:")
print(result)
x
# Verify that the function returns a string
assert isinstance(result, str), "git_diff should return a string"
