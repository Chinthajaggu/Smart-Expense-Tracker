"""
models.py - Pydantic data models for the Expense Tracker API.

Pydantic handles automatic validation so we don't have to write
manual if/else checks for every field.
"""

from pydantic import BaseModel, field_validator
from datetime import date
from typing import Optional
import uuid


class ExpenseCreate(BaseModel):
    """
    Model used when a client POSTs a new expense.
    The 'id' and any server-generated fields are NOT included here.
    """
    title: str
    amount: float
    category: str
    date: date  # Pydantic will parse "YYYY-MM-DD" strings automatically

    # --- Validators ---

    @field_validator("title")
    @classmethod
    def title_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title cannot be empty")
        return v.strip()

    @field_validator("category")
    @classmethod
    def category_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("category cannot be empty")
        return v.strip()

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("amount must be greater than 0")
        return v


class Expense(ExpenseCreate):
    """
    Full expense model — same as ExpenseCreate but includes the 'id'.
    This is what we store in expenses.json and return to clients.
    """
    id: str  # UUID string, e.g. "3f2e1d0c-..."

    @classmethod
    def create_new(cls, data: ExpenseCreate) -> "Expense":
        """
        Factory method: builds an Expense from ExpenseCreate data,
        auto-generating a unique ID.
        """
        return cls(
            id=str(uuid.uuid4()),
            title=data.title,
            amount=data.amount,
            category=data.category,
            date=data.date,
        )
