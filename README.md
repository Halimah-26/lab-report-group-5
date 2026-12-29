# Lab 6: Unit Testing with pytest

## Setup
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Run
    python -m pytest -v
    git log --oneline

## Layout
| Path | Purpose |
|---|---|
| src/__init__.py | Makes `src` an importable package |
| src/bank_account.py | BankAccount class (Task 6.1) |
| src/stack.py | Stack class built with TDD (Task 6.3) |
| tests/conftest.py | Shared fixtures, including a `yield` fixture |
| tests/test_bank_account.py | Normal, boundary and exception tests; parametrization |
| tests/test_stack.py | Stack tests |
| evidence/ | Captured pytest output for RED, GREEN and REFACTOR |
| reports/Lab6_Report.md | Lab report |
| pytest.ini | pytest configuration |
| requirements.txt | Dependencies |
| .gitignore | Files Git should ignore |
