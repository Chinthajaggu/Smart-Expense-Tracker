# Smart Expense Tracker

A simple, beginner-friendly REST API for tracking personal expenses, built with **Python 3.11+** and **FastAPI**. All data is stored locally in a JSON file — no database required.

---

## 📁 Folder Structure

```
Smart_Expense_Tracker/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── src/
│   ├── main.py          # App entry point, FastAPI setup
│   ├── models.py        # Pydantic data models & validation
│   ├── storage.py       # JSON file read/write helpers
│   ├── routes.py        # All API endpoint handlers
│   └── expenses.json    # Local data store (auto-managed)
└── tests/
    └── test_expenses.py # Pytest test suite
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Smart_Expense_Tracker.git
cd Smart_Expense_Tracker
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 Run the Server

```bash
cd src
uvicorn main:app --reload
```

The API will be live at: **http://127.0.0.1:8000**

Interactive docs (Swagger UI): **http://127.0.0.1:8000/docs**

---

## 🧪 Run Tests

From the **project root** directory:

```bash
pytest tests/ -v
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/expenses` | Add a new expense |
| `GET` | `/expenses` | Get all expenses |
| `GET` | `/expenses?category=Food` | Filter expenses by category |
| `GET` | `/expenses/total` | Get overall total + breakdown by category |
| `GET` | `/expenses/total?category=Food` | Get total for a specific category |
| `DELETE` | `/expenses/{id}` | Delete an expense by ID |

---

## 📋 Expense Fields

| Field | Type | Rules |
|-------|------|-------|
| `id` | string (UUID) | Auto-generated |
| `title` | string | Cannot be empty |
| `amount` | float | Must be > 0 |
| `category` | string | Cannot be empty |
| `date` | string | Format: `YYYY-MM-DD` |

---

## 🔧 Example curl Commands

### Add an expense
```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title": "Coffee", "amount": 4.50, "category": "Food", "date": "2024-01-15"}'
```

### Get all expenses
```bash
curl http://127.0.0.1:8000/expenses
```

### Filter by category
```bash
curl "http://127.0.0.1:8000/expenses?category=Food"
```

### Get overall total
```bash
curl http://127.0.0.1:8000/expenses/total
```

### Get total for a category
```bash
curl "http://127.0.0.1:8000/expenses/total?category=Food"
```

### Delete an expense
```bash
curl -X DELETE http://127.0.0.1:8000/expenses/YOUR-EXPENSE-UUID-HERE
```

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework |
| `uvicorn` | ASGI server to run FastAPI |
| `pydantic` | Data validation via models |
| `httpx` | HTTP client used by TestClient |
| `pytest` | Test runner |

---

## 💡 Design Decisions

- **No database** — a flat JSON file keeps the project portable and beginner-friendly.
- **Pydantic v2** — declarative validation with `@field_validator` instead of manual if/else logic.
- **Separation of concerns** — `models.py`, `storage.py`, and `routes.py` each have one clear responsibility, making the code easy to navigate.
- **`autouse` fixture in tests** — resets `expenses.json` before every test to guarantee test isolation.
