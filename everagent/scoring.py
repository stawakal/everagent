"""Deterministic hot/warm/cold scoring. The model does not invent the score."""

SOON = ("0-3", "3-6", "few months", "six months", "next few", "asap", "now")


def truthy(value) -> bool:
    return value is True or str(value).lower() in {"true", "yes", "1"}


def falsy(value) -> bool:
    return value is False or str(value).lower() in {"false", "no", "0", ""}


def score_lead(
    *,
    intent: str = "",
    timeline: str = "",
    has_buyer_agent: bool | str = False,
    buyer_agreement_signed: bool | str = False,
    needs_to_sell: bool | str = False,
    has_listing_agent: bool | str = False,
    opt_out: bool | str = False,
    wrong_number: bool | str = False,
) -> str:
    if truthy(opt_out) or truthy(wrong_number):
        return "cold"

    intent_l = str(intent or "").lower()
    timeline_l = str(timeline or "").lower()
    buyer = intent_l == "buyer"
    soon = any(token in timeline_l for token in SOON)
    no_signed_agent = falsy(has_buyer_agent) or falsy(buyer_agreement_signed)
    seller_ok = falsy(needs_to_sell) or (
        truthy(needs_to_sell) and falsy(has_listing_agent)
    )

    if buyer and soon and no_signed_agent and seller_ok:
        return "hot"

    if buyer or (intent_l == "nurture" and not truthy(opt_out)):
        return "warm"

    return "cold"


def format_alert(record: dict) -> str:
    name = record.get("first_name") or record.get("full_name") or "Lead"
    phone = record.get("phone") or "no phone"
    city = record.get("city") or ""
    beds = record.get("bedrooms") or "?"
    baths = record.get("bathrooms") or "?"
    price = record.get("price") or ""
    looking = f"Looking: {beds}bd/{baths}ba in {city}" + (f" ~ {price}" if price else "")
    lines = [
        "HOT LEAD — EverAgent qualification",
        "",
        f"{name} · {phone}",
        looking if city else None,
        f"Timeline: {record.get('timeline')}" if record.get("timeline") else None,
        f"Housing: {record.get('housing')}" if record.get("housing") else None,
        "Needs to sell current home: yes" if truthy(record.get("needs_to_sell")) else None,
        record.get("summary") or "",
    ]
    return "\n".join(line for line in lines if line)
