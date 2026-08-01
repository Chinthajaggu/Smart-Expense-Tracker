# conftest.py
# This file is automatically loaded by pytest before running any tests.
# It adds the src/ directory to Python's module search path so that
# test files can import from main.py, models.py, routes.py, etc.

import sys
import os

# Insert src/ into sys.path so pytest can find our app modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
