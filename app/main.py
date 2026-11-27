"""Nyanify: intentionally insecure FastAPI target for isolated local testing only."""
from fastapi import FastAPI

from app.core import seed_database
from app.routers import accounts, catalog, labs

app = FastAPI(title="Nyanify insecure lab", version="0.2.0")
app.include_router(accounts.router)
app.include_router(catalog.router)
app.include_router(labs.router)


@app.on_event("startup")
def startup() -> None:
    seed_database()


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "purrfectly insecure"}
