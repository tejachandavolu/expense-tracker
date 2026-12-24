# Expense Tracker (CLI)

A command-line expense tracker built with Python and SQLite.

## Features

- Add, list, edit, and delete expenses
- Monthly totals
- Money is stored as whole paise to avoid rounding errors
- Each expense belongs to a user, and users can only change their own expenses

## Project Structure

```text
backend/
├── app/
│   ├── db.py              # Database connection and setup
│   ├── money.py           # Rupee and paise conversion
│   └── services/
│       └── expense_service.py   # Business rules
├── tests/                 # Automated tests
├── expense_cli.py         # Terminal menu
├── schema.sql             # Database tables
└── pytest.ini
```

## Setup (Windows PowerShell)

```powershell
cd backend
python -m venv ..\.venv
..\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
```

## Run the tests

```powershell
pytest -v
```

## Run the app

```powershell
python expense_cli.py
```
