import hmac
import os
from datetime import date
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect

from app.db import init_db
from app.money import paise_to_display
from app.services.expense_service import CATEGORIES, PAYMENT_METHODS, ExpenseService

APP_PASSWORD = os.environ.get("APP_PASSWORD")
DB_PATH = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parent / "instance" / "expenses.db"),
    )
)

app = Flask(__name__)
if os.environ.get("RENDER_SERVICE_ID"):
    if not os.environ.get("SECRET_KEY"):
        raise RuntimeError("Set SECRET_KEY in the Render environment.")
    if not APP_PASSWORD:
        raise RuntimeError("Set APP_PASSWORD in the Render environment.")
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER_SERVICE_ID")),
)
CSRFProtect(app)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
init_db(str(DB_PATH))
app.jinja_env.filters["rupees"] = paise_to_display


@app.before_request
def require_authentication():
    if (
        APP_PASSWORD
        and request.endpoint not in {"login", "static"}
        and not session.get("authenticated")
    ):
        return redirect(url_for("login"))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if not APP_PASSWORD:
        return redirect(url_for("index"))
    if session.get("authenticated"):
        return redirect(url_for("index"))
    if request.method == "POST":
        submitted_password = request.form.get("password", "")
        if hmac.compare_digest(submitted_password, APP_PASSWORD):
            session.clear()
            session["authenticated"] = True
            return redirect(url_for("index"))
        flash("Incorrect password.")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


def get_service() -> ExpenseService:
    """Create a service for the local user. Each request gets its own connection."""
    service = ExpenseService(str(DB_PATH))
    service.ensure_local_user()
    return service


@app.route("/")
def index():
    service = get_service()
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    return render_template(
        "index.html",
        expenses=service.list_expenses(),
        total=service.monthly_total(month),
        month=month,
        categories=CATEGORIES,
        payment_methods=PAYMENT_METHODS,
    )


@app.route("/expenses", methods=["POST"])
def add_expense():
    service = get_service()
    try:
        service.add_expense(
            request.form.get("amount", ""),
            request.form.get("category", ""),
            request.form.get("payment_method", ""),
            request.form.get("expense_date", ""),
            request.form.get("description", "").strip(),
        )
        flash("Expense saved.")
    except ValueError as error:
        flash(f"Not saved: {error}")
    return redirect(url_for("index"))


@app.route("/expenses/<int:expense_id>/delete", methods=["POST"])
def delete_expense(expense_id: int):
    service = get_service()
    if service.delete_expense(expense_id):
        flash("Deleted.")
    else:
        flash("No expense with that ID in your account.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
