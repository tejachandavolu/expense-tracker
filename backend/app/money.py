from decimal import Decimal, InvalidOperation


def rupees_to_paise(value: str) -> int:
    """Convert user input such as '250.50' into an integer number of paise."""
    try:
        amount = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError("Amount must be a number")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount can have at most two decimal places")

    return int(amount * 100)


def paise_to_display(paise: int) -> str:
    """Format paise as a rupee string, for example 25050 becomes '₹250.50'."""
    return f"₹{paise // 100:,}.{paise % 100:02d}"
