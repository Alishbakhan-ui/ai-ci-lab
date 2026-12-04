"""Practice Q5: print a pytest command that runs only the tests for the changed files.

Usage: python ml/select_tests.py app/orders.py app/inventory.py
"""
import os
import sys

changed = sys.argv[1:]
selected = []
for path in changed:
    name = os.path.basename(path)
    if path.startswith("tests/") and name.startswith("test_") and name.endswith(".py"):
        test_file = path                                  # a changed test runs itself
    elif path.startswith("app/") and name.endswith(".py") and name != "__init__.py":
        test_file = f"tests/test_{name}"                  # app/orders.py -> tests/test_orders.py
    else:
        test_file = None
    if test_file is None or not os.path.exists(test_file):
        selected = []                                     # no mapping: run everything
        break
    if test_file not in selected:
        selected.append(test_file)

if selected:
    print("python -m pytest " + " ".join(selected) + " -v")
else:
    print("python -m pytest tests -v")
