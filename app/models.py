from datetime import datetime, timezone
from decimal import Decimal
from . import db

class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    recipients = db.relationship("Recipient", backref="customer", cascade="all, delete-orphan")
    transfers = db.relationship("Transfer", backref="customer")

class Recipient(db.Model):
    __tablename__ = "recipients"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)

class Transfer(db.Model):
    __tablename__ = "transfers"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False, index=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey("recipients.id"), nullable=False, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    fee = db.Column(db.Numeric(12, 2), nullable=False)
    total = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(10), nullable=False, default="PENDING", index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    recipient = db.relationship("Recipient")

    __table_args__ = (
        db.CheckConstraint("amount >= 10 AND amount <= 1000", name="ck_transfer_amount"),
        db.CheckConstraint("fee >= 2 AND total = amount + fee", name="ck_transfer_totals"),
        db.CheckConstraint("status IN ('PENDING','PAID','FAILED','CANCELLED')", name="ck_transfer_status"),
    )

    def as_dict(self):
        return {
            "id": self.id, "customerId": self.customer_id, "recipientId": self.recipient_id,
            "recipientName": self.recipient.name if self.recipient else None,
            "amount": f"{Decimal(self.amount):.2f}", "fee": f"{Decimal(self.fee):.2f}",
            "total": f"{Decimal(self.total):.2f}", "status": self.status,
            "createdAt": self.created_at.isoformat()
        }
