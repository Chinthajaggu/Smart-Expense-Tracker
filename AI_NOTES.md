# AI Notes

## How AI Was Used in This Project

This project was built with the assistance of an AI coding assistant (Google Antigravity). Below is an honest account of how that assistance was used and how I engaged with the output.

---

## What the AI Helped With

- **Initial project structure** — The AI suggested the folder layout (`src/`, `tests/`), file names, and how to separate concerns across `models.py`, `storage.py`, and `routes.py`.
- **Boilerplate code** — The AI generated the initial versions of all source files, including the Pydantic models, file I/O helpers, route handlers, and test cases.
- **Documentation** — The AI drafted `README.md` including the curl command examples and endpoint table.

---

## What I Did

- **Reviewed all generated code** — I read through every file line by line to understand what it does and why.
- **Tested every endpoint manually** — I ran the server and used the Swagger UI (`/docs`) and curl commands to verify each endpoint behaved as expected.
- **Verified validation rules** — I confirmed that empty titles, zero/negative amounts, wrong date formats, and missing fields all return the correct 422 error.
- **Ran the full test suite** — I executed `pytest tests/ -v` and confirmed all tests pass.
- **Fixed any issues found** — Where the AI output had gaps or needed adjustment, I corrected it before submission.
- **Understood every decision** — I can explain why each file exists, what each function does, and why specific HTTP status codes were chosen.

---

## What Was Not Done

- No code was copied blindly without understanding it.
- No advanced patterns (dependency injection, repositories, service layers, auth) were introduced — the project was kept intentionally simple and beginner-readable.
- No external databases, Docker, or CI/CD were added.

---

## Summary

AI was used as a productivity tool — similar to using documentation, Stack Overflow, or a senior developer for guidance. All final decisions, reviews, and validations were done by me. The submitted code reflects my understanding of the project.
