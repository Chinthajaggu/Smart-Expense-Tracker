"""
tests/test_expenses.py - Pytest test suite for the Expense Tracker API.

Uses FastAPI's TestClient (built on httpx) to simulate HTTP requests
without needing a running server.

IMPORTANT: Each test resets expenses.json to an empty state so tests
are fully independent and don't affect each other.
"""

import sys
import os
import json
import pytest

# Make sure Python can find the src/ modules when running pytest from the root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fastapi.testclient import TestClient
from main import app

# Path to the data file used by the app
DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "src", "expenses.json")

# Create the TestClient — this lets us call the API without a live server
client = TestClient(app)


# ---------------------------------------------------------------------------
# Helper: reset the JSON file before every test
# ---------------------------------------------------------------------------
@pytest.fixture(autouse=True)
def reset_expenses():
    """
    This fixture runs automatically before every test.
    It clears expenses.json so each test starts with a clean slate.
    """
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)
    yield  # test runs here
    # (optional cleanup after test — nothing needed in this case)


# ---------------------------------------------------------------------------
# Helper function: add a sample expense via the API
# ---------------------------------------------------------------------------
def add_sample_expense(
    title="Coffee",
    amount=4.50,
    category="Food",
    date="2024-01-15"
):
    """Convenience function to POST a single expense and return the response."""
    return client.post("/expenses", json={
        "title": title,
        "amount": amount,
        "category": category,
        "date": date,
    })


# ===========================================================================
# 1. Add Expense Tests
# ===========================================================================

class TestAddExpense:

    def test_add_expense_success(self):
        """A valid expense should be created and returned with status 201."""
        response = add_sample_expense()

        assert response.status_code == 201
        data = response.json()

        assert data["title"] == "Coffee"
        assert data["amount"] == 4.50
        assert data["category"] == "Food"
        assert data["date"] == "2024-01-15"
        assert "id" in data  # UUID must be present
        assert len(data["id"]) == 36  # UUID4 format: 8-4-4-4-12

    def test_add_expense_empty_title(self):
        """An empty title should return 422 Unprocessable Entity."""
        response = client.post("/expenses", json={
            "title": "   ",   # whitespace-only
            "amount": 10.0,
            "category": "Food",
            "date": "2024-01-15",
        })
        assert response.status_code == 422

    def test_add_expense_zero_amount(self):
        """Amount of 0 should be rejected with 422."""
        response = client.post("/expenses", json={
            "title": "Coffee",
            "amount": 0,
            "category": "Food",
            "date": "2024-01-15",
        })
        assert response.status_code == 422

    def test_add_expense_negative_amount(self):
        """Negative amount should be rejected with 422."""
        response = client.post("/expenses", json={
            "title": "Coffee",
            "amount": -5.0,
            "category": "Food",
            "date": "2024-01-15",
        })
        assert response.status_code == 422

    def test_add_expense_empty_category(self):
        """An empty category should return 422."""
        response = client.post("/expenses", json={
            "title": "Coffee",
            "amount": 4.50,
            "category": "",
            "date": "2024-01-15",
        })
        assert response.status_code == 422

    def test_add_expense_invalid_date_format(self):
        """A date not in YYYY-MM-DD format should return 422."""
        response = client.post("/expenses", json={
            "title": "Coffee",
            "amount": 4.50,
            "category": "Food",
            "date": "15-01-2024",  # wrong format
        })
        assert response.status_code == 422

    def test_add_expense_missing_field(self):
        """Missing a required field should return 422."""
        response = client.post("/expenses", json={
            "title": "Coffee",
            "amount": 4.50,
            # 'category' and 'date' are missing
        })
        assert response.status_code == 422


# ===========================================================================
# 2. Get All Expenses Tests
# ===========================================================================

class TestGetExpenses:

    def test_get_expenses_empty(self):
        """When no expenses exist, return an empty list with 200."""
        response = client.get("/expenses")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_expenses_returns_all(self):
        """All added expenses should be returned."""
        add_sample_expense(title="Coffee", category="Food")
        add_sample_expense(title="Bus ticket", category="Transport")

        response = client.get("/expenses")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_get_expenses_contains_correct_data(self):
        """Returned expenses should have the correct field values."""
        add_sample_expense(title="Laptop", amount=999.99, category="Tech")

        response = client.get("/expenses")
        data = response.json()

        assert data[0]["title"] == "Laptop"
        assert data[0]["amount"] == 999.99
        assert data[0]["category"] == "Tech"


# ===========================================================================
# 3. Filter Expenses by Category Tests
# ===========================================================================

class TestFilterByCategory:

    def test_filter_by_category_success(self):
        """Only expenses in the requested category should be returned."""
        add_sample_expense(title="Pizza", category="Food")
        add_sample_expense(title="Uber", category="Transport")
        add_sample_expense(title="Burger", category="Food")

        response = client.get("/expenses?category=Food")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 2
        assert all(e["category"] == "Food" for e in data)

    def test_filter_by_category_case_insensitive(self):
        """Category filter should be case-insensitive."""
        add_sample_expense(title="Pizza", category="Food")

        response = client.get("/expenses?category=food")
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_filter_by_category_not_found(self):
        """A category with no matching expenses should return 404."""
        add_sample_expense(title="Coffee", category="Food")

        response = client.get("/expenses?category=Electronics")
        assert response.status_code == 404

    def test_filter_by_category_empty_string(self):
        """An empty category query param should return 400."""
        response = client.get("/expenses?category=")
        assert response.status_code == 400


# ===========================================================================
# 4. Total Expenses Tests
# ===========================================================================

class TestTotalExpenses:

    def test_total_overall(self):
        """Overall total should sum all expense amounts."""
        add_sample_expense(title="Coffee", amount=4.50, category="Food")
        add_sample_expense(title="Bus", amount=2.00, category="Transport")

        response = client.get("/expenses/total")
        assert response.status_code == 200

        data = response.json()
        assert data["overall_total"] == 6.50
        assert "by_category" in data
        assert data["by_category"]["Food"] == 4.50
        assert data["by_category"]["Transport"] == 2.00

    def test_total_by_category(self):
        """Total for a specific category should only include matching expenses."""
        add_sample_expense(title="Pizza", amount=12.00, category="Food")
        add_sample_expense(title="Burger", amount=8.00, category="Food")
        add_sample_expense(title="Bus", amount=2.00, category="Transport")

        response = client.get("/expenses/total?category=Food")
        assert response.status_code == 200

        data = response.json()
        assert data["category"] == "Food"
        assert data["total"] == 20.00

    def test_total_by_category_not_found(self):
        """Requesting total for a non-existent category should return 404."""
        add_sample_expense(title="Coffee", category="Food")

        response = client.get("/expenses/total?category=Sports")
        assert response.status_code == 404

    def test_total_empty_expenses(self):
        """With no expenses, overall total should be 0.0."""
        response = client.get("/expenses/total")
        assert response.status_code == 200
        data = response.json()
        assert data["overall_total"] == 0.0
        assert data["by_category"] == {}

    def test_total_by_category_empty_string(self):
        """An empty category query param on /total should return 400."""
        response = client.get("/expenses/total?category=")
        assert response.status_code == 400


# ===========================================================================
# 5. Delete Expense Tests
# ===========================================================================

class TestDeleteExpense:

    def test_delete_expense_success(self):
        """Deleting an existing expense should return 200 and a message."""
        # First, add an expense and capture its ID
        create_response = add_sample_expense()
        expense_id = create_response.json()["id"]

        # Delete it
        delete_response = client.delete(f"/expenses/{expense_id}")
        assert delete_response.status_code == 200
        assert "deleted successfully" in delete_response.json()["message"]

        # Confirm it's gone
        get_response = client.get("/expenses")
        assert get_response.json() == []

    def test_delete_expense_not_found(self):
        """Deleting a non-existent ID should return 404."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/expenses/{fake_id}")
        assert response.status_code == 404

    def test_delete_only_removes_target(self):
        """Deleting one expense should not affect other expenses."""
        r1 = add_sample_expense(title="Coffee", category="Food")
        r2 = add_sample_expense(title="Bus", category="Transport")

        # Delete only the first expense
        client.delete(f"/expenses/{r1.json()['id']}")

        remaining = client.get("/expenses").json()
        assert len(remaining) == 1
        assert remaining[0]["title"] == "Bus"
