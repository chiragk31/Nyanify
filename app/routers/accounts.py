"""Account endpoints deliberately containing auth and injection flaws."""
import jwt
from fastapi import APIRouter, Header, HTTPException, Query

from app.core import JWT_SECRET, connection, lab_enabled
from app.models import Login

router = APIRouter(tags=["accounts"])


@router.get("/users")
def search_users(name: str = Query("")) -> list[dict[str, object]]:
    """VULNERABLE: SQL injection and excessive data exposure."""
    lab_enabled()
    query = f"SELECT id, username, password, email FROM users WHERE username LIKE '%{name}%'"
    with connection() as db:
        return [dict(row) for row in db.execute(query).fetchall()]


@router.post("/login")
def login(body: Login) -> dict[str, str]:
    """VULNERABLE: plaintext password comparison and a non-expiring weak JWT."""
    lab_enabled()
    with connection() as db:
        user = db.execute("SELECT * FROM users WHERE username = ?", (body.username,)).fetchone()
    if not user:
        raise HTTPException(404, "user does not exist")
    if body.password != user["password"]:
        raise HTTPException(401, "wrong password")
    token = jwt.encode({"sub": user["username"], "role": "user"}, JWT_SECRET, algorithm="HS256")
    return {"access_token": token, "password_echo": body.password}


@router.get("/admin")
def admin(x_role: str | None = Header(default=None)) -> dict[str, str]:
    """VULNERABLE: authorization trusts a caller-supplied header."""
    lab_enabled()
    if x_role != "admin":
        raise HTTPException(403, "admin role required")
    return {"flag": "nyanify{client_controlled_authorization}"}
