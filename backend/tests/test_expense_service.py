import pytest

from app.db import init_db
from app.services.expense_service import ExpenseService


@pytest.fixture
def service(tmp_path):
    db = str(tmp_path / "test.db")
    init_db(db)
    svc = ExpenseService(db, user_id=1)
    svc.ensure_local_user()
    return svc


def test_add_and_list(service):
    service.add_expense("250.50", "Food", "Cash", "2026-12-01", "Lunch")
    items = service.list_expenses()
    assert len(items) == 1
    assert items[0]["amount_paise"] == 25050


def test_rejects_unknown_category(service):
    with pytest.raises(ValueError):
        service.add_expense("10", "Fun", "Cash", "2026-12-01")


def test_rejects_bad_date(service):
    with pytest.raises(ValueError):
        service.add_expense("10", "Food", "Cash", "01/12/2026")


def test_delete_removes_expense(service):
    new_id = service.add_expense("100", "Bills", "UPI", "2026-12-02")
    assert service.delete_expense(new_id) is True
    assert service.list_expenses() == []


def test_monthly_total_counts_only_that_month(service):
    service.add_expense("100", "Food", "Cash", "2026-12-01")
    service.add_expense("50", "Food", "Cash", "2026-12-20")
    service.add_expense("999", "Food", "Cash", "2026-11-30")
    assert service.monthly_total("2026-12") == 15000


def test_cannot_delete_another_users_expense(tmp_path):
    db = str(tmp_path / "test.db")
    init_db(db)
    owner = ExpenseService(db, user_id=1)
    owner.ensure_local_user()
    other = ExpenseService(db, user_id=2)
    other.ensure_local_user()

    expense_id = owner.add_expense("100", "Food", "Cash", "2026-12-01")

    assert other.delete_expense(expense_id) is False
    assert len(owner.list_expenses()) == 1


def test_update_changes_fields(service):
    expense_id = service.add_expense("100", "Food", "Cash", "2026-12-01", "Old")
    updated = service.update_expense(expense_id, "350", "Transport", "UPI", "2026-12-03", "New")

    assert updated is True
    item = service.list_expenses()[0]
    assert item["amount_paise"] == 35000
    assert item["category"] == "Transport"
    assert item["payment_method"] == "UPI"
    assert item["expense_date"] == "2026-12-03"
    assert item["description"] == "New"


def test_update_rejects_invalid_category(service):
    expense_id = service.add_expense("100", "Food", "Cash", "2026-12-01")
    with pytest.raises(ValueError):
        service.update_expense(expense_id, "100", "Fun", "Cash", "2026-12-01", "")


def test_cannot_update_another_users_expense(tmp_path):
    db = str(tmp_path / "test.db")
    init_db(db)
    owner = ExpenseService(db, user_id=1)
    owner.ensure_local_user()
    other = ExpenseService(db, user_id=2)
    other.ensure_local_user()

    expense_id = owner.add_expense("100", "Food", "Cash", "2026-12-01")

    assert other.update_expense(expense_id, "999", "Food", "Cash", "2026-12-01", "") is False
    assert owner.list_expenses()[0]["amount_paise"] == 10000
