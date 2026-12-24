# Expense Tracker (CLI and Web)

A command-line and local web expense tracker built with Python and SQLite.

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
├── templates/
│   └── index.html         # Web interface
├── expense_cli.py         # Terminal menu
├── web_app.py             # Flask web server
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

## Run the CLI

```powershell
python expense_cli.py
```

## Run the web app

```powershell
python web_app.py
```

Open `http://127.0.0.1:5000` in your browser. Local debug mode is disabled by default; `FLASK_DEBUG=1` enables it for local development.

## Deploy to Render

For a Render web service, set the root directory to `backend`, the build command to
`pip install -r requirements.txt`, and the start command to:

```sh
gunicorn --bind "${HOST:-0.0.0.0}:${PORT:-10000}" web_app:app
```

Set a strong `SECRET_KEY` environment variable in Render. You can generate one
locally with `python -c "import secrets; print(secrets.token_hex(32))"`.
Also set a strong `APP_PASSWORD`; the app uses one shared password for its single
expense account. Set both variables in Render, not in the source code.
For persistent SQLite storage, set `DATABASE_PATH` to a file on a mounted disk.

**Security note:** Anyone with the shared password can view, add, and delete
expenses in the same account. Do not share the password or use this as a
multi-user account system.
