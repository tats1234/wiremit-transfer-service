from datetime import datetime, timedelta, timezone
from decimal import Decimal
from . import db
from .models import Customer, Recipient, Transfer

def seed_database():
    # Seed only an empty database; never overwrite existing customer records.
    if db.session.query(Customer).first():
        return
    customers = [
        Customer(name="John Moyo", email="john@example.test"),
        Customer(name="Peter Dube", email="peter@example.test"),
        Customer(name="Sarah Ndlovu", email="sarah@example.test"),
    ]
    db.session.add_all(customers)
    db.session.flush()
    recipients = [
        Recipient(customer_id=customers[0].id, name="Mary"),
        Recipient(customer_id=customers[0].id, name="James"),
        Recipient(customer_id=customers[1].id, name="David"),
        Recipient(customer_id=customers[2].id, name="Grace"),
    ]
    db.session.add_all(recipients)
    db.session.flush()
    now = datetime.now(timezone.utc)
    transfers = [
        (0, 0, "100.00", "PENDING", 2),
        (0, 1, "50.00", "PAID", 30),
        (1, 2, "66.67", "PENDING", 90),
        (2, 3, "200.00", "FAILED", 4),
        (0, 0, "10.00", "CANCELLED", 50),
        (1, 2, "300.00", "PAID", 8),
        (2, 3, "75.00", "PENDING", 3),
        (0, 1, "1000.00", "PAID", 12),
        (1, 2, "120.00", "FAILED", 70),
        (0, 0, "25.00", "PENDING", 0),
    ]
    for ci, ri, amount, status, hours in transfers:
        value = Decimal(amount)
        fee = max((value * Decimal("0.03")).quantize(Decimal("0.01")), Decimal("2.00"))
        db.session.add(Transfer(customer_id=customers[ci].id, recipient_id=recipients[ri].id,
            amount=value, fee=fee, total=value + fee, status=status,
            created_at=now - timedelta(hours=hours)))
    db.session.commit()
