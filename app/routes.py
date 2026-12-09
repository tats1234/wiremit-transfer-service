from decimal import Decimal, InvalidOperation
from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from . import db
from .models import Customer, Recipient, Transfer
from .fees import calculate_fee

api = Blueprint("api", __name__)
VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}

def error(message, status):
    return jsonify(error=message), status

def parse_amount(raw):
    # Decimal keeps money calculations exact.
    try:
        amount = Decimal(str(raw))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("amount must be a valid number")
    if not amount.is_finite() or amount < Decimal("10") or amount > Decimal("1000"):
        raise ValueError("amount must be between USD 10 and USD 1,000")
    if amount.as_tuple().exponent < -2:
        raise ValueError("amount may have at most 2 decimal places")
    return amount.quantize(Decimal("0.01"))

def parse_id(raw, field):
    if isinstance(raw, bool):
        raise ValueError(f"{field} must be a positive integer")
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a positive integer")
    if value < 1 or str(value) != str(raw).strip():
        raise ValueError(f"{field} must be a positive integer")
    return value

@api.post("/transfers")
def create_transfer():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Request body must be a JSON object", 400)
    for field in ("customerId", "recipientId", "amount"):
        if field not in data:
            return error(f"Missing field: {field}", 400)
    try:
        customer_id = parse_id(data["customerId"], "customerId")
        recipient_id = parse_id(data["recipientId"], "recipientId")
    except ValueError as exc:
        return error(str(exc), 400)
    try:
        amount = parse_amount(data["amount"])
    except ValueError as exc:
        return error(str(exc), 400)

    customer = db.session.get(Customer, customer_id)
    recipient = db.session.get(Recipient, recipient_id)
    if not customer:
        return error("Customer not found", 404)
    if not recipient:
        return error("Recipient not found", 404)
    if recipient.customer_id != customer.id:
        return error("Recipient does not belong to this customer", 403)

    fee = calculate_fee(amount)
    transfer = Transfer(customer_id=customer.id, recipient_id=recipient.id,
                        amount=amount, fee=fee, total=amount + fee, status="PENDING")
    try:
        db.session.add(transfer)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return error("Could not save transfer", 500)
    return jsonify(transfer=transfer.as_dict()), 201

@api.get("/transfers/<int:transfer_id>")
def get_transfer(transfer_id):
    transfer = db.session.get(Transfer, transfer_id)
    return (jsonify(transfer=transfer.as_dict()), 200) if transfer else error("Transfer not found", 404)

@api.patch("/transfers/<int:transfer_id>/cancel")
def cancel_transfer(transfer_id):
    transfer = db.session.get(Transfer, transfer_id)
    if not transfer:
        return error("Transfer not found", 404)
    if transfer.status != "PENDING":
        return error("Only PENDING transfers can be cancelled", 409)
    transfer.status = "CANCELLED"
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return error("Could not cancel transfer", 500)
    return jsonify(transfer=transfer.as_dict()), 200

@api.get("/customers/<int:customer_id>/transfers")
def customer_transfers(customer_id):
    if not db.session.get(Customer, customer_id):
        return error("Customer not found", 404)
    query = select(Transfer).where(Transfer.customer_id == customer_id)
    status = request.args.get("status")
    if status:
        status = status.upper()
        if status not in VALID_STATUSES:
            return error("Invalid status filter", 400)
        query = query.where(Transfer.status == status)
    transfers = db.session.scalars(query.order_by(Transfer.created_at.desc())).all()
    return jsonify(transfers=[item.as_dict() for item in transfers])
