"""Dangerous sink endpoints used only to test scanner detections in a sandbox."""
import base64
import pickle
from pathlib import Path

import requests
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse

from app.core import JWT_SECRET, UPLOADS, lab_enabled
from app.models import Note, SerializedPayload

router = APIRouter(tags=["vulnerability-lab"])
NOTES: dict[int, str] = {}


@router.get("/files")
def read_file(path: str) -> dict[str, str]:
    """VULNERABLE: unrestricted filesystem path allows traversal/disclosure."""
    lab_enabled()
    try:
        return {"path": path, "content": Path(path).read_text(encoding="utf-8")}
    except OSError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.get("/fetch")
def fetch_url(url: str) -> dict[str, object]:
    """VULNERABLE: unvalidated destination permits SSRF."""
    lab_enabled()
    response = requests.get(url, timeout=3)
    return {"status": response.status_code, "body": response.text[:2000]}


@router.post("/deserialize")
def deserialize(body: SerializedPayload) -> dict[str, str]:
    """VULNERABLE: attacker-controlled pickle can execute code."""
    lab_enabled()
    return {"result": repr(pickle.loads(base64.b64decode(body.payload)))}


@router.get("/debug/config")
def debug_config() -> dict[str, str]:
    """VULNERABLE: secret/configuration disclosure."""
    lab_enabled()
    return {"jwt_secret": JWT_SECRET, "uploads": str(UPLOADS), "environment": "development"}


@router.post("/notes")
def create_note(note: Note) -> dict[str, int]:
    """VULNERABLE: unescaped HTML is kept and rendered later."""
    lab_enabled()
    note_id = len(NOTES) + 1
    NOTES[note_id] = note.content
    return {"id": note_id}


@router.get("/notes/{note_id}", response_class=HTMLResponse)
def view_note(note_id: int) -> str:
    lab_enabled()
    content = NOTES.get(note_id)
    if content is None:
        raise HTTPException(404, "note not found")
    return f"<html><body><h1>Nyanify note</h1><article>{content}</article></body></html>"
