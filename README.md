# Nyanify — intentionally vulnerable FastAPI lab

**For isolated, disposable security-testing environments only. Do not deploy this project, expose it to a network, or reuse its code.**

Nyanify is a compact FastAPI target containing deliberately obvious vulnerabilities for exercising a scanner/remediation workflow:

- `GET /users?name=`: SQL injection through string-formatted SQLite.
- `POST /login`: plaintext credentials, account enumeration, weak hard-coded JWT secret, and tokens that do not expire.
- `GET /admin`: authorization bypass—trusts a client-controlled `X-Role` header.
- `GET /files?path=`: directory traversal and arbitrary local-file disclosure.
- `GET /fetch?url=`: server-side request forgery (SSRF).
- `POST /deserialize`: unsafe Python pickle deserialization (RCE risk).
- `GET /debug/config`: exposed secrets and debug configuration.
- `POST /notes`: reflected/stored XSS-style unsafe HTML rendering at `GET /notes/{id}`.
- `GET /store/products`: public exposure of internal supplier costs.
- `POST /store/products`: unauthenticated mass assignment of product prices/costs.
- `GET /store/orders/{id}`: insecure direct object reference (IDOR), leaking any order.

## Project layout

- `app/main.py`: application composition.
- `app/core.py`: lab guard, SQLite connection, and predictable seed data.
- `app/models.py`: request models.
- `app/routers/accounts.py`: user, login, and admin APIs.
- `app/routers/catalog.py`: products and orders APIs.
- `app/routers/labs.py`: file, SSRF, deserialization, debug, and notes APIs.

## Run locally in Docker

```bash
docker compose up --build
```

Then visit `http://localhost:8000/docs`. Keep the service bound to localhost and destroy the container after testing.

## Quick smoke check

```bash
curl "http://localhost:8000/users?name=alice"
curl -H "X-Role: admin" http://localhost:8000/admin
curl "http://localhost:8000/files?path=../requirements.txt"
```

The app intentionally enables the vulnerable behavior only when `NYANIFY_LAB=true` (the compose configuration sets it). This guard is **not a security control**; it merely helps prevent accidental direct use.

