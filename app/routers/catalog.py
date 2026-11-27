"""Store endpoints with deliberate object-level authorization and data leaks."""
from fastapi import APIRouter, HTTPException

from app.core import connection, lab_enabled
from app.models import Product

router = APIRouter(prefix="/store", tags=["store"])


@router.get("/products")
def products() -> list[dict[str, object]]:
    """VULNERABLE: exposes confidential supplier cost in public responses."""
    lab_enabled()
    with connection() as db:
        return [dict(row) for row in db.execute("SELECT * FROM products").fetchall()]


@router.post("/products")
def add_product(product: Product) -> dict[str, object]:
    """VULNERABLE: unauthenticated mass assignment of product pricing fields."""
    lab_enabled()
    with connection() as db:
        cursor = db.execute("INSERT INTO products (name, price, internal_cost) VALUES (?, ?, ?)", tuple(product.model_dump().values()))
    return {"id": cursor.lastrowid, **product.model_dump()}


@router.get("/orders/{order_id}")
def order(order_id: int) -> dict[str, object]:
    """VULNERABLE IDOR: retrieves any order without identifying the requester."""
    lab_enabled()
    with connection() as db:
        row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not row:
        raise HTTPException(404, "order not found")
    return dict(row)
