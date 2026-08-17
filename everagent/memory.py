"""Lead memory. JSON locally; Firestore when USE_FIRESTORE=true."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LEADS_PATH = DATA_DIR / "leads.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not LEADS_PATH.exists():
        return {}
    try:
        return json.loads(LEADS_PATH.read_text())
    except json.JSONDecodeError:
        return {}


def _write(store: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LEADS_PATH.write_text(json.dumps(store, indent=2))


def _firestore_client():
    if os.getenv("USE_FIRESTORE", "").lower() != "true":
        return None
    project = os.getenv("GOOGLE_CLOUD_PROJECT")
    if not project:
        return None
    from google.cloud import firestore

    return firestore.Client(project=project)


def upsert_lead(lead_id: str, fields: dict) -> dict:
    lead_id = lead_id.strip()
    payload = {k: v for k, v in fields.items() if v is not None}
    payload["lead_id"] = lead_id
    payload["updated_at"] = _now()

    client = _firestore_client()
    if client:
        ref = client.collection("leads").document(lead_id)
        existing = ref.get()
        merged = (existing.to_dict() or {}) if existing.exists else {}
        if "created_at" not in merged:
            payload["created_at"] = _now()
        merged.update(payload)
        ref.set(merged, merge=True)
        return merged

    store = _read()
    merged = store.get(lead_id, {})
    if "created_at" not in merged:
        payload["created_at"] = _now()
    merged.update(payload)
    store[lead_id] = merged
    _write(store)
    return merged


def get_lead(lead_id: str) -> dict | None:
    lead_id = lead_id.strip()
    client = _firestore_client()
    if client:
        snap = client.collection("leads").document(lead_id).get()
        return snap.to_dict() if snap.exists else None
    return _read().get(lead_id)


def list_leads() -> list[dict]:
    client = _firestore_client()
    if client:
        return [doc.to_dict() or {} for doc in client.collection("leads").stream()]
    store = _read()
    return list(store.values())
