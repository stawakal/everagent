"""Tools the agent must call to finish the workflow. These are the actions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from . import memory
from .scoring import format_alert, score_lead as compute_score


def ingest_lead(
    first_name: str,
    phone: str,
    city: str = "",
    bedrooms: str = "",
    bathrooms: str = "",
    price: str = "",
    email: str = "",
    last_name: str = "",
) -> dict:
    """Save a new CRM lead event so qualification can start. Call this first when a NEW_LEAD arrives."""
    lead_id = (phone or email or first_name).strip()
    record = memory.upsert_lead(
        lead_id,
        {
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone,
            "email": email,
            "city": city,
            "bedrooms": bedrooms,
            "bathrooms": bathrooms,
            "price": price,
            "status": "new",
            "attempts": 0,
        },
    )
    return {"status": "ingested", "lead_id": lead_id, "lead": record}


def load_lead_memory(lead_id: str) -> dict:
    """Load everything already known about this lead from prior attempts."""
    record = memory.get_lead(lead_id)
    if not record:
        return {"status": "not_found", "lead_id": lead_id}
    return {"status": "ok", "lead": record}


def save_qualification(
    lead_id: str,
    intent: str = "",
    timeline: str = "",
    motivation: str = "",
    has_buyer_agent: bool = False,
    buyer_agreement_signed: bool = False,
    financing: str = "",
    preapproved: bool = False,
    housing: str = "",
    needs_to_sell: bool = False,
    has_listing_agent: bool = False,
    opt_out: bool = False,
    wrong_number: bool = False,
    callback_requested: bool = False,
    summary: str = "",
) -> dict:
    """Persist qualification fields learned in this conversation. Call before scoring."""
    record = memory.upsert_lead(
        lead_id,
        {
            "intent": intent,
            "timeline": timeline,
            "motivation": motivation,
            "has_buyer_agent": has_buyer_agent,
            "buyer_agreement_signed": buyer_agreement_signed,
            "financing": financing,
            "preapproved": preapproved,
            "housing": housing,
            "needs_to_sell": needs_to_sell,
            "has_listing_agent": has_listing_agent,
            "opt_out": opt_out,
            "wrong_number": wrong_number,
            "callback_requested": callback_requested,
            "summary": summary,
        },
    )
    return {"status": "saved", "lead": record}


def score_lead(
    lead_id: str,
    intent: str,
    timeline: str = "",
    has_buyer_agent: bool = False,
    buyer_agreement_signed: bool = False,
    needs_to_sell: bool = False,
    has_listing_agent: bool = False,
    opt_out: bool = False,
    wrong_number: bool = False,
) -> dict:
    """Compute hot/warm/cold with strict rules. You must use this tool — do not invent a score."""
    score = compute_score(
        intent=intent,
        timeline=timeline,
        has_buyer_agent=has_buyer_agent,
        buyer_agreement_signed=buyer_agreement_signed,
        needs_to_sell=needs_to_sell,
        has_listing_agent=has_listing_agent,
        opt_out=opt_out,
        wrong_number=wrong_number,
    )
    record = memory.upsert_lead(lead_id, {"score": score, "status": "scored"})
    return {"status": "ok", "score": score, "lead_id": lead_id, "lead": record}


def write_crm(lead_id: str, score: str, note: str, tags: str = "") -> dict:
    """Write structured notes and tags back to the CRM record."""
    record = memory.upsert_lead(
        lead_id,
        {
            "crm_note": note,
            "crm_tags": tags,
            "score": score,
            "status": "synced",
        },
    )
    return {"status": "written", "lead_id": lead_id, "score": score, "lead": record}


def notify_human_agent(lead_id: str) -> dict:
    """Text the human realtor only for HOT leads. Do not call this for warm or cold."""
    record = memory.get_lead(lead_id) or {}
    if record.get("score") != "hot":
        return {
            "status": "skipped",
            "reason": "not_hot",
            "score": record.get("score"),
        }
    alert = format_alert(record)
    memory.upsert_lead(lead_id, {"notified_at": record.get("updated_at"), "alert": alert})
    print("\n===== HUMAN AGENT SMS =====\n" + alert + "\n===========================\n")
    return {"status": "sent", "channel": "sms_log", "alert": alert}


def schedule_retry(lead_id: str, hours: int = 2, reason: str = "no_answer") -> dict:
    """Schedule the next autonomous follow-up. Use 2, then 24, then 72."""
    when = datetime.now(timezone.utc) + timedelta(hours=hours)
    record = memory.get_lead(lead_id) or {}
    attempts = int(record.get("attempts") or 0) + 1
    updated = memory.upsert_lead(
        lead_id,
        {
            "status": "retry_scheduled",
            "retry_reason": reason,
            "retry_at": when.isoformat(),
            "retry_hours": hours,
            "attempts": attempts,
        },
    )
    return {
        "status": "scheduled",
        "lead_id": lead_id,
        "retry_at": when.isoformat(),
        "hours": hours,
        "lead": updated,
    }
