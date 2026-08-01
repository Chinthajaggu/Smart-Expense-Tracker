"""
storage.py - Helper functions for reading and writing expenses.json.

All data is stored as a flat JSON array on disk.
These two functions are the only place in the project that touch the file,
keeping I/O isolated and easy to understand.
"""

import json
import os
from typing import List
from models import Expense

# Path to the JSON file, relative to this file's location.
DATA_FILE = os.path.join(os.path.dirname(__file__), "expenses.json")


def load_expenses() -> List[Expense]:
    """
    Read all expenses from the JSON file and return them as a list of
    Expense objects.

    - If the file doesn't exist yet, return an empty list (first run).
    - Each raw dict from JSON is parsed through the Expense Pydantic model
      so we always get validated, typed objects back.
    """
    if not os.path.exists(DATA_FILE):
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)  # raw_data is a list of dicts

    # Convert each dict into a typed Expense object
    return [Expense(**item) for item in raw_data]


def save_expenses(expenses: List[Expense]) -> None:
    """
    Write the full list of Expense objects to the JSON file, overwriting
    whatever was there before.

    We use model_dump() to convert Pydantic objects → plain dicts,
    and default=str so that date objects serialize to "YYYY-MM-DD" strings.
    """
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        data = [expense.model_dump() for expense in expenses]
        json.dump(data, f, indent=2, default=str)
