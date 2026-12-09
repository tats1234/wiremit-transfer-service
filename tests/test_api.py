def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"

def test_create_transfer(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "100.00"
    })
    assert response.status_code == 201
    assert response.json["transfer"]["fee"] == "3.00"
    assert response.json["transfer"]["total"] == "103.00"
    assert response.json["transfer"]["status"] == "PENDING"

def test_reject_invalid_amount(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "5"
    })
    assert response.status_code == 400
    assert "between USD 10" in response.json["error"]

def test_reject_malformed_amount(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "not money"
    })
    assert response.status_code == 400
    assert response.json["error"] == "amount must be a valid number"

def test_reject_invalid_customer_id(client):
    response = client.post("/transfers", json={
        "customerId": "1.5", "recipientId": 1, "amount": "50"
    })
    assert response.status_code == 400
    assert response.json["error"] == "customerId must be a positive integer"

def test_reject_another_customers_recipient(client):
    response = client.post("/transfers", json={
        "customerId": 1, "recipientId": 3, "amount": "50"
    })
    assert response.status_code == 403

def test_cancel_pending_transfer(client):
    created = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "100"
    }).json["transfer"]
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 200
    assert response.json["transfer"]["status"] == "CANCELLED"

def test_missing_transfer(client):
    assert client.get("/transfers/99999").status_code == 404

def test_get_transfer_and_filter_by_status(client):
    created = client.post("/transfers", json={
        "customerId": 1, "recipientId": 1, "amount": "50"
    }).json["transfer"]
    found = client.get(f"/transfers/{created['id']}")
    assert found.status_code == 200
    assert found.json["transfer"]["id"] == created["id"]

    pending = client.get("/customers/1/transfers?status=pending")
    assert pending.status_code == 200
    assert all(item["status"] == "PENDING" for item in pending.json["transfers"])

def test_cancel_non_pending_transfer_returns_conflict(client):
    response = client.patch("/transfers/2/cancel")
    assert response.status_code == 409
