from __future__ import annotations

from copy import deepcopy
import re
import unicodedata

from src.retrieval.dietary import dietary_status, filter_dietary_candidates
from src.retrieval.dish_constraints import attribute_status


SEMANTIC_WEIGHT = 0.50
DISH_WEIGHT = 0.20
PREFERENCE_WEIGHT = 0.20
REVIEW_WEIGHT = 0.10

_BUDGET_PRICES = {
    "cheap": {"$", "cheap", "budget"},
    "moderate": {"$$", "moderate"},
    "expensive": {"$$$", "$$$$", "expensive", "fine dining"},
}


def _text(record: dict) -> str:
    values: list[str] = []
    for value in record.values():
        if isinstance(value, str):
            values.append(value)
        elif isinstance(value, list):
            values.extend(str(v) for v in value)
    return " ".join(values).casefold()


def _matches(value, wanted) -> bool:
    if not value or not wanted:
        return False
    values = value if isinstance(value, list) else [value]
    wants = wanted if isinstance(wanted, list) else [wanted]
    return any(str(a).casefold() == str(b).casefold() for a in values for b in wants)


def preference_score(record: dict, preferences: dict, *, dish_terms: list[str] | None = None) -> float:
    components: list[float] = []
    if preferences.get("cuisine"):
        components.append(1.0 if _matches(record.get("cuisine"), preferences["cuisine"]) else 0.0)
    if preferences.get("budget") or preferences.get("price"):
        wanted = preferences.get("price")
        if not wanted:
            wanted = _BUDGET_PRICES.get(str(preferences.get("budget", "")).lower(), {str(preferences.get("budget"))})
        components.append(1.0 if _matches(record.get("price") or record.get("price_level"), list(wanted) if isinstance(wanted, set) else wanted) else 0.0)
    if preferences.get("location"):
        location = str(preferences["location"]).casefold()
        record_location = str(record.get("location") or "").casefold()
        components.append(1.0 if location and record_location and (location in record_location or record_location in location) else 0.0)
    atmosphere = preferences.get("atmosphere") or []
    if atmosphere:
        haystack = _text(record)
        components.append(1.0 if any(str(term).casefold() in haystack for term in atmosphere) else 0.0)
    dietary = preferences.get("dietary_preferences") or []
    if dietary:
        components.append(sum(dietary_status(record, term) is True for term in dietary) / len(dietary))
    for key in ('dish_form','serving_temperature','light_meal_fit','delicate_flavor'):
        if preferences.get(key) is not None:
            components.append(float(attribute_status(record, key, preferences[key]) is True))
    if not components:
        return 0.0
    return sum(components) / len(components)


def _dish_score(record: dict, dish_terms: list[str] | None) -> float:
    if not dish_terms:
        return 0.0
    haystack = _text(record)
    matches = sum(1 for term in dish_terms if term and str(term).casefold() in haystack)
    return matches / len(dish_terms)


def _name_key(value: str, *, fold_accents: bool = False) -> str:
    text = unicodedata.normalize("NFC", value).casefold()
    if fold_accents:
        text = "".join(char for char in unicodedata.normalize("NFD", text)
                       if unicodedata.category(char) != "Mn").replace("đ", "d")
    return " ".join(re.findall(r"[^\W_]+", text, flags=re.UNICODE))


def _named_dish_matches(candidates: list[dict], query: str | None) -> set[str]:
    """Recognize an unambiguous whole-name lookup in already eligible dishes.

    Accept optional neutral 'món/món ăn/dish' framing; do not match names
    embedded in negations, alternatives, comparisons or variant descriptions.
    Accent-insensitive fallback is allowed only for a unique concept identity.
    """
    if not query or query.lstrip().startswith("-"):
        return set()
    body = _name_key(query)
    bodies = [body]
    for prefix in ("món ăn ", "mon an ", "món ", "mon ", "dish "):
        if body.startswith(prefix):
            bodies.append(body[len(prefix):])
            break
    bodies += [value[:-5] for value in bodies if value.endswith(" dish")]
    if not body:
        return set()
    for fold_accents in (False, True):
        for value in bodies:
            wanted = _name_key(value, fold_accents=fold_accents)
            matches, identities = set(), set()
            for item in candidates:
                record = item.get("record") or {}
                if record.get("entity_type") != "dish":
                    continue
                names = [record.get(key) for key in ("name", "name_vi", "name_en")]
                if any(isinstance(name, str) and wanted == _name_key(name, fold_accents=fold_accents)
                       for name in names):
                    matches.add(str(item["id"]))
                    identities.add(str(record.get("concept_id") or item["id"]))
            if matches:
                return matches if len(identities) == 1 else set()
    return set()


def preference_mismatches(record: dict, preferences: dict) -> list[str]:
    mismatches: list[str] = []
    for key in ("cuisine", "budget", "location", "atmosphere", "dietary_preferences", "dish_form", "serving_temperature", "light_meal_fit", "delicate_flavor"):
        if preferences.get(key) is not None and preferences.get(key) != [] and preferences.get(key) != "" and preference_score(record, {key: preferences[key]}) < 1.0:
            mismatches.append(key)
    return mismatches


def rerank_candidates(candidates: list[dict], preferences: dict, *, dish_terms: list[str] | None = None, review_scores: dict[str, float] | None = None, query: str | None = None) -> list[dict]:
    candidates = filter_dietary_candidates(candidates, preferences.get("dietary_preferences") or [], [])
    if not candidates:
        return []
    raw_semantic = [max(0.0, float(item.get("fusion_score", 0.0))) for item in candidates]
    high = max(raw_semantic) if raw_semantic else 0.0
    semantic = [score / high if high > 0 else 0.0 for score in raw_semantic]
    reviews = review_scores or {}
    named_matches = _named_dish_matches(candidates, query)
    ranked: list[dict] = []
    for item, semantic_score in zip(candidates, semantic):
        out = deepcopy(item)
        record = dict(out.get("record") or {})
        if out.get("document"):
            record["_document"] = out["document"]
        name_match = str(item["id"]) in named_matches
        dish_score = max(_dish_score(record, dish_terms), float(name_match))
        pref_score = preference_score(record, preferences, dish_terms=dish_terms)
        review_score = max(0.0, min(1.0, float(reviews.get(str(out.get("id")), 0.0))))
        score = SEMANTIC_WEIGHT * semantic_score + DISH_WEIGHT * dish_score + PREFERENCE_WEIGHT * pref_score + REVIEW_WEIGHT * review_score
        out["ranking_components"] = {"semantic": semantic_score, "dish": dish_score, "preference": pref_score, "review": review_score}
        out["ranking_score"] = score
        out["name_match"] = name_match
        mismatches = preference_mismatches(record, preferences)
        out["match_type"] = "relaxed" if mismatches else "exact"
        out["preference_mismatches"] = mismatches
        out["dietary_unknown"] = [term for term in preferences.get("dietary_preferences", [])
                                  if dietary_status(record, term) is None]
        ranked.append(out)
    return sorted(ranked, key=lambda item: -item["ranking_score"])
