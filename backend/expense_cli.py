import sys
from pathlib import Path

from app.db import init_db
from app.money import paise_to_display
from app.services.expense_service import CATEGORIES, PAYMENT_METHODS, ExpenseService

DB_PATH = Path(__file__).resolve().parent / "instance" / "expenses.db"


def ask(prompt: str) -> str:
    return input(prompt).strip()


def choose(options, title: str, current: str | None = None) -> str:
    """Show a numbered list and keep asking until the user picks a valid number.
    Pressing Enter with no input keeps the current value when one is given."""
    print(f"\n{title}:")
    for number, option in enumerate(options, start=1):
        marker = "  (current)" if option == current else ""
        print(f"  {number}. {option}{marker}")
    while True:
        picked = ask("Enter number" + (" (Enter to keep current): " if current else ": "))
        if current and picked == "":
            return current
        if picked.isdigit() and 1 <= int(picked) <= len(options):
            return options[int(picked) - 1]
        print("Please enter a number from the list.")


def show_table(items) -> None:
    print(f"\n{'ID':<5}{'Date':<12}{'Category':<15}{'Payment':<9}{'Amount':>12}  Description")
    print("-" * 70)
    for item in items:
        print(
            f"{item['id']:<5}{item['expense_date']:<12}{item['category']:<15}"
            f"{item['payment_method']:<9}{paise_to_display(item['amount_paise']):>12}  "
            f"{item['description'] or ''}"
        )


def add_expense(service: ExpenseService) -> None:
    amount = ask("Amount in rupees (e.g. 250.50): ")
    category = choose(CATEGORIES, "Category")
    payment = choose(PAYMENT_METHODS, "Payment method")
    date_text = ask("Date (YYYY-MM-DD): ")
    description = ask("Description (optional): ")
    try:
        new_id = service.add_expense(amount, category, payment, date_text, description)
        print(f"Saved expense #{new_id}.")
    except ValueError as error:
        print(f"Not saved: {error}")


def list_expenses(service: ExpenseService) -> None:
    items = service.list_expenses()
    if not items:
        print("No expenses yet.")
        return
    show_table(items)


def edit_expense(service: ExpenseService) -> None:
    items = service.list_expenses()
    if not items:
        print("No expenses to edit.")
        return
    show_table(items)

    text = ask("\nEnter the ID to edit: ")
    if not text.isdigit():
        print("The ID must be a number.")
        return
    expense_id = int(text)
    current = next((item for item in items if item["id"] == expense_id), None)
    if current is None:
        print("No expense with that ID in your account.")
        return

    print("Press Enter on any field to keep its current value.")
    amount_now = paise_to_display(current["amount_paise"]).replace("₹", "").replace(",", "")
    amount = ask(f"Amount in rupees [{amount_now}]: ") or amount_now
    category = choose(CATEGORIES, "Category", current["category"])
    payment = choose(PAYMENT_METHODS, "Payment method", current["payment_method"])
    date_text = ask(f"Date (YYYY-MM-DD) [{current['expense_date']}]: ") or current["expense_date"]
    description = ask(f"Description [{current['description'] or ''}]: ") or (current["description"] or "")

    try:
        if service.update_expense(expense_id, amount, category, payment, date_text, description):
            print("Updated.")
        else:
            print("Nothing was updated.")
    except ValueError as error:
        print(f"Not saved: {error}")


def delete_expense(service: ExpenseService) -> None:
    text = ask("Enter the ID to delete: ")
    if not text.isdigit():
        print("The ID must be a number.")
        return
    if service.delete_expense(int(text)):
        print("Deleted.")
    else:
        print("No expense with that ID in your account.")


def monthly_total(service: ExpenseService) -> None:
    month = ask("Month (YYYY-MM): ")
    total = service.monthly_total(month)
    print(f"Total for {month}: {paise_to_display(total)}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    init_db(str(DB_PATH))
    service = ExpenseService(str(DB_PATH))
    service.ensure_local_user()

    actions = {
        "1": add_expense,
        "2": list_expenses,
        "3": edit_expense,
        "4": delete_expense,
        "5": monthly_total,
    }

    while True:
        print("\n=== Expense Tracker ===")
        print("1. Add expense")
        print("2. List expenses")
        print("3. Edit expense")
        print("4. Delete expense")
        print("5. Monthly total")
        print("6. Exit")
        choice = ask("Choose an option: ")

        if choice == "6":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action(service)
        else:
            print("Please choose a number from 1 to 6.")


if __name__ == "__main__":
    main()
