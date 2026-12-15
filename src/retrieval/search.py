from __future__ import annotations

from typing import Any

from src.retrieval.dietary import dietary_clause


_BUDGET_PRICES = {
    "cheap": ["$", "cheap", "budget"],
    "moderate": ["$$", "moderate"],
    "expensive": ["$$$", "$$$$", "expensive", "fine dining"],
}


def filter_location_budget_candidates(candidates: list[dict], strict: dict) -> list[dict]:
    """Reapply metadata constraints to merged results, including web candidates.

    Match the existing Chroma location/price semantics. Missing evidence cannot
    satisfy a mandatory constraint; an explicit price takes precedence over budget.
    """
    location = strict.get("location")
    price = strict.get("price")
    budget = strict.get("budget")
    prices = ([price] if price else
              _BUDGET_PRICES.get(str(budget).lower(), [budget]) if budget else None)
    output = []
    for candidate in candidates:
        record = candidate.get("record") or {}
        if location and record.get("location") != location:
            continue
        if prices is not None and record.get("price") not in prices:
            continue
        output.append(candidate)
    return output


def build_where(preferences: dict[str, Any] | None, *, strict_only: bool = False) -> dict | None:
    preferences = preferences or {}
    source = preferences.get("strict_constraints", {}) if strict_only else preferences
    if strict_only and not isinstance(source, dict):
        source = {}
    clauses: list[dict] = []
    cuisine = source.get("cuisine")
    if cuisine:
        clauses.append({"cuisine": {"$in": cuisine}} if isinstance(cuisine, list) else {"cuisine": {"$eq": cuisine}})
    price = source.get("price")
    if price:
        clauses.append({"price": {"$eq": price}})
    elif source.get("budget"):
        budget = str(source["budget"]).lower()
        mapped = _BUDGET_PRICES.get(budget, [source["budget"]])
        clauses.append({"price": {"$in": mapped}})
    location = source.get("location")
    if location:
        clauses.append({"location": {"$eq": location}})
    dietary = source.get("dietary_preferences")
    if dietary:
        values = dietary if isinstance(dietary, list) else [dietary]
        # All dietary restrictions must hold; FoodDocument uses boolean fields,
        # while older restaurant/recipe records may use a dietary string.
        clauses.extend(dietary_clause(value) for value in values)
    if source.get('dish_form'):
        clauses.append({'dish_form': {'$in': ['noodle_soup','noodle_dish']}} if source['dish_form']=='noodle'
                       else {'is_soup': {'$eq': True}} if source['dish_form']=='soup'
                       else {'dish_form': {'$eq': source['dish_form']}})
    if source.get('excluded_concept_id'):
        clauses.append({'concept_id': {'$ne': source['excluded_concept_id']}})
    if source.get('serving_temperature'):
        temperature = source['serving_temperature']
        clauses.append({'serving_temperature': {'$in': ['cold', 'room_temperature']}}
                       if temperature=='cold' else {'serving_temperature': {'$eq': temperature}})
    if source.get('low_spice_confirmed') is not None:
        clauses.append({'low_spice_confirmed': {'$eq': source['low_spice_confirmed']}})
    if not clauses:
        return None
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}


def search_restaurants(store, query: str, preferences: dict | None = None, k: int = 5, *, strict_only: bool = False) -> list[dict]:
    return store.search("restaurants", query, preferences or {}, k=k, modality="text", strict_only=strict_only)


def search_recipes(store, query: str, preferences: dict | None = None, k: int = 5, *, strict_only: bool = False) -> list[dict]:
    return store.search("recipes", query, preferences or {}, k=k, modality="text", strict_only=strict_only)


def search_dishes(store, query: str, k: int = 5) -> list[dict]:
    return store.search("dish", query, {}, k=k, modality="text")


def search_reviews(store, query: str, k: int = 5) -> list[dict]:
    return store.search("review", query, {}, k=k, modality="text")
