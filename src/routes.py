"""
routes.py - All API endpoint definitions for the Expense Tracker.

Each function handles one endpoint. FastAPI reads the type hints and
automatically validates incoming data and serializes outgoing data.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from models import Expense, ExpenseCreate
from storage import load_expenses, save_expenses

# APIRouter lets us keep route definitions separate from the app setup in main.py.
router = APIRouter()


# ---------------------------------------------------------------------------
# POST /expenses  — Add a new expense
# ---------------------------------------------------------------------------
@router.post("/expenses", response_model=Expense, status_code=201)
def add_expense(expense_data: ExpenseCreate):
    """
    Accept a JSON body with title, amount, category, and date.
    Generate a unique ID, save the expense, and return the full object.

    Returns 201 Created on success.
    Returns 422 Unprocessable Entity automatically if validation fails
    (Pydantic handles this for us).
    """
    expenses = load_expenses()

    # Build a full Expense (with auto-generated ID) from the incoming data
    new_expense = Expense.create_new(expense_data)

    expenses.append(new_expense)
    save_expenses(expenses)

    return new_expense


# ---------------------------------------------------------------------------
# GET /expenses  — View all expenses (optional: filter by category)
# ---------------------------------------------------------------------------
@router.get("/expenses", response_model=List[Expense])
def get_expenses(category: Optional[str] = Query(default=None)):
    """
    Return all expenses. Optionally filter by category using a query param:
      GET /expenses              → all expenses
      GET /expenses?category=Food → only Food expenses

    Returns 400 Bad Request if the category filter is an empty string.
    Returns 404 Not Found if no expenses match the given category.
    """
    expenses = load_expenses()

    # If a category filter was provided, validate and apply it
    if category is not None:
        if not category.strip():
            raise HTTPException(
                status_code=400,
                detail="category filter cannot be empty"
            )

        filtered = [e for e in expenses if e.category.lower() == category.strip().lower()]

        if not filtered:
            raise HTTPException(
                status_code=404,
                detail=f"No expenses found for category '{category}'"
            )

        return filtered

    return expenses


# ---------------------------------------------------------------------------
# GET /expenses/total  — Calculate total expenses
# ---------------------------------------------------------------------------
@router.get("/expenses/total")
def get_total(category: Optional[str] = Query(default=None)):
    """
    Calculate total spending. Two modes:
      GET /expenses/total              → overall total + breakdown by category
      GET /expenses/total?category=Food → total for Food only

    Returns 400 if the category filter is empty.
    Returns 404 if no expenses match the given category.
    """
    expenses = load_expenses()

    if category is not None:
        # --- Total for a specific category ---
        if not category.strip():
            raise HTTPException(
                status_code=400,
                detail="category filter cannot be empty"
            )

        filtered = [e for e in expenses if e.category.lower() == category.strip().lower()]

        if not filtered:
            raise HTTPException(
                status_code=404,
                detail=f"No expenses found for category '{category}'"
            )

        total = sum(e.amount for e in filtered)
        return {
            "category": category.strip(),
            "total": round(total, 2)
        }

    # --- Overall total + breakdown by category ---
    overall_total = sum(e.amount for e in expenses)

    # Build a per-category breakdown
    by_category: dict = {}
    for e in expenses:
        by_category[e.category] = round(
            by_category.get(e.category, 0) + e.amount, 2
        )

    return {
        "overall_total": round(overall_total, 2),
        "by_category": by_category
    }


# ---------------------------------------------------------------------------
# DELETE /expenses/{id}  — Delete an expense by ID
# ---------------------------------------------------------------------------
@router.delete("/expenses/{expense_id}", status_code=200)
def delete_expense(expense_id: str):
    """
    Find the expense with the given ID and remove it.

    Returns 200 with a confirmation message on success.
    Returns 404 Not Found if no expense with that ID exists.
    """
    expenses = load_expenses()

    # Find the expense we want to delete
    expense_to_delete = next((e for e in expenses if e.id == expense_id), None)

    if expense_to_delete is None:
        raise HTTPException(
            status_code=404,
            detail=f"Expense with id '{expense_id}' not found"
        )

    # Remove it from the list and persist the change
    expenses = [e for e in expenses if e.id != expense_id]
    save_expenses(expenses)

    return {"message": f"Expense '{expense_to_delete.title}' deleted successfully"}
