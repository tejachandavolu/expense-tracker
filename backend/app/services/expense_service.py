from datetime import date

from app.db import get_connection
from app.money import rupees_to_paise

CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Entertainment", "Health", "Other")
PAYMENT_METHODS = ("Cash", "UPI", "Card")

class ExpenseService:
    """Rules for expenses. It has no print or input code, so tests can call it directly."""

    def __init__(self, db_path: str, user_id: int = 1):
        self.db_path = db_path
        self.user_id = user_id

    def _connect(self):
        return get_connection(self.db_path)

    def ensure_local_user(self) -> None:
        """Create the local user row the expenses belong to, if it doesn't exist yet."""
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR IGNORE INTO users (id, username, email, password_hash) "
                "VALUES (?, 'local', ?, 'not-used')",
                (self.user_id, f"local{self.user_id}@example.com"),
            )
            conn.commit()
        finally:
            conn.close()

    def _validate(self, amount_text, category, payment_method, expense_date) -> int:
        """Check the fields shared by add and update. Returns the amount in paise."""
        if category not in CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")
        if payment_method not in PAYMENT_METHODS:
            raise ValueError(f"Payment method must be one of: {', '.join(PAYMENT_METHODS)}")
        date.fromisoformat(expense_date)  # raises ValueError if not YYYY-MM-DD
        return rupees_to_paise(amount_text)

    def add_expense(self, amount_text, category, payment_method, expense_date, description=""):
        amount_paise = self._validate(amount_text, category, payment_method, expense_date)

        conn = self._connect()
        try:
            cursor = conn.execute(
                "INSERT INTO expenses "
                "(user_id, amount_paise, category, payment_method, expense_date, description) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (self.user_id, amount_paise, category, payment_method, expense_date, description),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def update_expense(self, expense_id, amount_text, category, payment_method, expense_date, description=""):
        """Update only if the expense belongs to this user. Returns True if one row changed."""
        amount_paise = self._validate(amount_text, category, payment_method, expense_date)

        conn = self._connect()
        try:
            cursor = conn.execute(
                "UPDATE expenses SET amount_paise = ?, category = ?, payment_method = ?, "
                "expense_date = ?, description = ?, updated_at = datetime('now') "
                "WHERE id = ? AND user_id = ?",
                (amount_paise, category, payment_method, expense_date, description,
                 expense_id, self.user_id),
            )
            conn.commit()
            return cursor.rowcount == 1
        finally:
            conn.close()

    def list_expenses(self) -> list[dict]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT id, amount_paise, category, payment_method, expense_date, description "
                "FROM expenses WHERE user_id = ? "
                "ORDER BY expense_date DESC, id DESC",
                (self.user_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def delete_expense(self, expense_id: int) -> bool:
        """Delete only if the expense belongs to this user. Returns True if one row was deleted."""
        conn = self._connect()
        try:
            cursor = conn.execute(
                "DELETE FROM expenses WHERE id = ? AND user_id = ?",
                (expense_id, self.user_id),
            )
            conn.commit()
            return cursor.rowcount == 1
        finally:
            conn.close()

    def monthly_total(self, month: str) -> int:
        """Total in paise for a month written as 'YYYY-MM'."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(amount_paise), 0) AS total FROM expenses "
                "WHERE user_id = ? AND substr(expense_date, 1, 7) = ?",
                (self.user_id, month),
            ).fetchone()
            return row["total"]
        finally:
            conn.close()
