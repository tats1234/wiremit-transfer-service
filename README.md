# Wiremit Transfer Service

A Flask service for creating and tracking USD transfers. It records transfer details but does not process payments.

## Run with Docker

1. Install Docker Desktop.
2. Copy `.env.example` to `.env` and set a local database password.
3. Start the API and PostgreSQL:

   ```bash
   docker compose up --build
   ```

4. Open <http://localhost:8000> for the dashboard. Stop with `Ctrl+C`.

PostgreSQL loads `schema.sql` and `db_seed.sql` when its data volume is first created. To reload the fictional example records, run `docker compose down -v` and start again. This removes the local database volume.

## Run locally

Python 3.12 and PostgreSQL are recommended. To run locally with SQLite, open a terminal in this folder and run:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m flask --app wsgi run --debug
```

SQLite is the default for local development and creates fictional example records on first start. Set `DATABASE_URL` to use PostgreSQL. The app reads database settings from the environment.

## Tests

```bash
pytest -q
```

Tests use a temporary in-memory SQLite database. On every push and pull request, GitHub Actions runs the tests and builds the Docker images, starts the API and PostgreSQL database, and checks the live health endpoint.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Returns database health |
| POST | `/transfers` | Validates and creates a pending transfer |
| GET | `/transfers/{id}` | Gets one transfer |
| PATCH | `/transfers/{id}/cancel` | Cancels a pending transfer |
| GET | `/customers/{id}/transfers` | Lists newest first; accepts `?status=PENDING` |

Create request:

```json
{"customerId": 1, "recipientId": 1, "amount": "100.00"}
```

Amounts must be USD 10–1,000 with up to two decimal places. The fee is 3%, rounded to cents, with a USD 2 minimum. Invalid input returns 400, unknown records return 404, a recipient belonging to another customer returns 403, and cancelling a non-pending transfer returns 409.

## SQL files

`schema.sql` defines the tables and constraints. `db_seed.sql` adds three fictional customers, four recipients and ten transfers. `queries.sql` contains the three requested reporting queries.

## Focus and next steps

I focused on backend correctness: money uses `Decimal`, inputs are validated, database constraints protect stored values, and tests cover creation, lookup, filtering, cancellation and invalid input. The dashboard makes the main transfer actions easy to review. With more time, I would add authentication, migrations and PostgreSQL integration tests.

Assumptions: transfer amounts are USD and have at most two decimal places. Authentication and payment-provider integration are outside this first version, so it does not process real payments.
