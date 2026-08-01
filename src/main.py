"""
main.py - Application entry point.

Creates the FastAPI app, registers routes, and runs the server.
To start the server: uvicorn main:app --reload
"""

from fastapi import FastAPI
from routes import router

# Create the FastAPI application instance
app = FastAPI(
    title="Smart Expense Tracker",
    description="A simple REST API to track personal expenses using a local JSON file.",
    version="1.0.0",
)

# Register all routes defined in routes.py
app.include_router(router)


# ---------------------------------------------------------------------------
# Run directly with: python main.py
# (Alternatively, use: uvicorn main:app --reload)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
