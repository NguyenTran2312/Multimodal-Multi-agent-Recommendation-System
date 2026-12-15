"""Evidence-based dietary checks. Unknown is distinct from compatible."""
from __future__ import annotations

import re
import unicodedata

ALIASES = {
    "vegetarian": {"vegetarian", "chay", "ăn chay"},
    "vegan": {"vegan", "thuần chay", "thuan chay"},
    "gluten-free": {"gluten-free", "gluten free"},
}
FIELDS = {"vegetarian": "vegetarian", "vegan": "vegan", "gluten-free": "gluten_free"}


def normalize_dietary(value: str) -> str:
    value = unicodedata.normalize("NFC", str(value)).strip().casefold()
    return next((name for name, aliases in ALIASES.items() if value in aliases), value)


def dietary_status(record: dict, requirement: str) -> bool | None:
    """Only explicit boolean assertions or legacy dietary tags are evidence.

    Do not infer safety from dish names, photos or incomplete ingredient lists.
    Explicit negatives take precedence over contradictory legacy labels.
    """
    wanted = normalize_dietary(requirement)
    if wanted == "vegan" and record.get("vegetarian") is False:
        return False
    value = record.get(FIELDS.get(wanted, ""))
    if isinstance(value, bool):
        return value
    if wanted == "vegetarian" and record.get("vegan") is True:
        return True
    raw = record.get("dietary") or []
    tags = raw if isinstance(raw, list) else re.split(r"[,;|]", str(raw))
    tags = {normalize_dietary(tag) for tag in tags}
    if wanted in {"vegan", "vegetarian"} and tags & {"non-vegetarian", "non vegetarian", "omnivore"}:
        return False
    if wanted in tags or (wanted == "vegetarian" and "vegan" in tags):
        return True
    return None


def dietary_clause(requirement: str) -> dict:
    wanted = normalize_dietary(requirement)
    accepted = set(ALIASES.get(wanted, {wanted}))
    fields = [FIELDS[wanted]] if wanted in FIELDS else []
    if wanted == "vegetarian":
        fields.append("vegan")
        accepted |= ALIASES["vegan"]
    # Chroma metadata comparisons are case sensitive; preserve common legacy tags.
    accepted |= {tag.title() for tag in accepted} | {tag.upper() for tag in accepted}
    clauses = [{field: {"$eq": True}} for field in fields]
    clauses.append({"dietary": {"$in": sorted(accepted)}})
    return clauses[0] if len(clauses) == 1 else {"$or": clauses}


def filter_dietary_candidates(candidates: list[dict], soft: list[str], strict: list[str]) -> list[dict]:
    output = []
    for item in candidates:
        record = item.get("record", {})
        if not all(dietary_status(record, term) is True for term in strict):
            continue
        if any(dietary_status(record, term) is False for term in soft):
            continue
        out = dict(item)
        out["dietary_unknown"] = [term for term in soft if dietary_status(record, term) is None]
        output.append(out)
    return output
