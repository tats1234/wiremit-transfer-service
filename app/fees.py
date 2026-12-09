from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
MIN_FEE = Decimal("2.00")
RATE = Decimal("0.03")

def calculate_fee(amount):
    """Return the 3% fee, rounded to cents, with a USD 2 minimum."""
    value = Decimal(str(amount))
    if not value.is_finite():
        raise ValueError("Amount must be a finite number.")
    fee = (value * RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MIN_FEE)
