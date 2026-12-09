-- PostgreSQL schema for the Wiremit transfer-service practical.
CREATE TABLE IF NOT EXISTS customers (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS recipients (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL
);
CREATE TABLE IF NOT EXISTS transfers (
    id BIGSERIAL PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(id),
    recipient_id BIGINT NOT NULL REFERENCES recipients(id),
    amount NUMERIC(12,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee NUMERIC(12,2) NOT NULL CHECK (fee >= 2),
    total NUMERIC(12,2) NOT NULL CHECK (total = amount + fee),
    status VARCHAR(10) NOT NULL CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_transfers_customer_created ON transfers(customer_id, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_transfers_status_created ON transfers(status, created_at);
