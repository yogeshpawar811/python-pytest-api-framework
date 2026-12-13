# Enterprise Python API Quality Engineering

Synthetic banking API with real PostgreSQL transactions, JWT role checks, independent payment schema, external HTTP failure stub, parallel PyTest and Excel round-trip cases.

## Local execution
```sh
export JWT_SECRET=$(openssl rand -hex 32)
export DEMO_PASSWORD=$(openssl rand -hex 16)
export ADMIN_PASSWORD=$(openssl rand -hex 16)
docker compose up -d db external api
curl --retry 30 --retry-connrefused --retry-delay 1 -fsS http://localhost:8000/health
docker compose run --rm tests
docker compose down -v
```
See [architecture](docs/ARCHITECTURE.md) and [100 interview questions](docs/INTERVIEW.md). CI runs real HTTP tests against PostgreSQL, exports JUnit, Allure raw results, coverage and dependency audit. See Actions for verified results.

## Limitations
Two HTTP processes, synthetic single customer role, no OAuth server, no real notification delivery, no consumer-driven contract broker, no full dependency lockfile yet. Excel files generated during tests, not a standalone external workbook. Docker execution not verified by CI. No production banking data.
