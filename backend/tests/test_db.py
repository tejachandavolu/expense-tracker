import sqlite3

import pytest

from app.db import get_connection, init_db


@pytest.fixture
def db_path(tmp_path):
    """Create a fresh, empty database for each test."""
    path = tmp_path / "test.db"
    init_db(str(path))
    return str(path)


def insert_user(conn, email="a@example.com"):
    cursor = conn.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("alice", email, "hash-not-real"),
    )
    conn.commit()
    return cursor.lastrowid


def test_init_creates_tables(db_path):
    conn = get_connection(db_path)
    tables = {row["name"] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    )}
    conn.close()
    assert {"users", "expenses"} <= tables


def test_duplicate_email_is_rejected(db_path):
    conn = get_connection(db_path)
    insert_user(conn, email="same@example.com")
    with pytest.raises(sqlite3.IntegrityError):
        insert_user(conn, email="same@example.com")
    conn.close()


def test_zero_amount_is_rejected(db_path):
    conn = get_connection(db_path)
    user_id = insert_user(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO expenses (user_id, amount_paise, category, payment_method, expense_date) "
            "VALUES (?, 0, 'Food', 'Cash', '2026-12-01')",
            (user_id,),
        )
    conn.close()


def test_expense_for_missing_user_is_rejected(db_path):
    conn = get_connection(db_path)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO expenses (user_id, amount_paise, category, payment_method, expense_date) "
            "VALUES (999, 1000, 'Food', 'Cash', '2026-12-01')"
        )
    conn.close()
