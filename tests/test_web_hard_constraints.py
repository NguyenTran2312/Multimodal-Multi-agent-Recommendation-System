import pytest

from src.agents.schemas import StrictConstraints, UserPreferences
from src.tools.web_search import RestaurantWebEvidence, WebSearchResult
from src.ui.chatbot import retrieve_candidates


def web_retrieval(preferences, venues, local_records=()):
    class Store:
        def has_collection(self, name):
            return False

        def search(self, kind, query, preferences, **kwargs):
            if kwargs["modality"] != "text":
                return []
            return [dict(id="local", record=record, distance=0.1) for record in local_records]

    class Web:
        def search(self, query, *, max_results):
            return [WebSearchResult(title="Fixture", url="https://example.test/fixture", snippet="Test evidence")]

    evidence = [RestaurantWebEvidence(name=name, source_url=f"https://example.test/{name}", **fields)
                for name, fields in venues]
    return retrieve_candidates(
        Store(), "restaurant open now", preferences,
        web_search_client=Web(), web_candidate_extractor=lambda results, query: evidence)


def test_web_fallback_rejects_conflicting_and_unknown_hard_location_and_budget():
    preferences = UserPreferences(strict_constraints=StrictConstraints(location="Hà Nội", budget="cheap"))
    venues = [
        ("wrong-both", dict(location="TP.HCM", price="$$$$")),
        ("wrong-location", dict(location="TP.HCM", price="$")),
        ("wrong-price", dict(location="Hà Nội", price="$$$$")),
        ("missing-location", dict(price="$")),
        ("missing-price", dict(location="Hà Nội")),
        ("valid", dict(location="Hà Nội", price="$")),
    ]
    rows = web_retrieval(preferences, venues)
    assert [row["record"]["name"] for row in rows] == ["valid"]


@pytest.mark.parametrize("strict,valid_price,invalid_price", [
    ({"budget": "cheap"}, "$", "$$"),
    ({"budget": "cheap"}, "budget", "expensive"),
    ({"budget": "moderate"}, "$$", "$"),
    ({"budget": "expensive"}, "$$$$", "$$"),
    ({"budget": "expensive"}, "fine dining", "cheap"),
    ({"price": "$$$"}, "$$$", "$$$$"),
    ({"price": "$$", "budget": "cheap"}, "$$", "$"),
])
def test_web_budget_and_explicit_price_follow_the_existing_filter_semantics(strict, valid_price, invalid_price):
    preferences = UserPreferences(strict_constraints=StrictConstraints(**strict))
    rows = web_retrieval(preferences, [
        ("wrong", dict(price=invalid_price)),
        ("unknown", {}),
        ("valid", dict(price=valid_price)),
    ])
    assert [row["record"]["name"] for row in rows] == ["valid"]


def test_rejected_web_candidates_do_not_displace_a_valid_local_candidate():
    preferences = UserPreferences(strict_constraints=StrictConstraints(location="Hà Nội", budget="cheap"))
    rows = web_retrieval(preferences,
        [(f"wrong-{i}", dict(location="TP.HCM", price="$$$$")) for i in range(5)],
        [dict(name="valid-local", location="Hà Nội", price="$")])
    assert [row["record"]["name"] for row in rows] == ["valid-local"]


def test_rejected_web_duplicate_does_not_hide_the_eligible_local_record():
    preferences = UserPreferences(strict_constraints=StrictConstraints(location="Hà Nội", budget="cheap"))
    rows = web_retrieval(preferences,
        [("same", dict(location="TP.HCM", price="$$$$"))],
        [dict(name="same", source_url="https://example.test/same", location="Hà Nội", price="$")])
    assert [row["id"] for row in rows] == ["local"]


def test_all_web_candidates_rejected_by_hard_constraints_returns_no_match():
    preferences = UserPreferences(strict_constraints=StrictConstraints(location="Hà Nội", budget="cheap"))
    assert web_retrieval(preferences, [("wrong", dict(location="TP.HCM", price="$$$$")), ("unknown", {})]) == []


def test_soft_location_and_budget_still_allow_a_labelled_fallback():
    rows = web_retrieval(UserPreferences(location="Hà Nội", budget="cheap"),
        [("alternative", dict(location="TP.HCM", price="$$$$"))])
    assert [row["record"]["name"] for row in rows] == ["alternative"]
    assert rows[0]["match_type"] == "relaxed"
    assert set(rows[0]["preference_mismatches"]) == {"location", "budget"}
