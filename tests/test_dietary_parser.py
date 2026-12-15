import unicodedata

import pytest

from src.agents.schemas import StrictConstraints, UserPreferences
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.ui.chatbot import build_runtime


@pytest.mark.parametrize("query,soft,strict", [
    ("Chỉ đề xuất món chay.", ["vegetarian"], ["vegetarian"]),
    ("Món vegan, bắt buộc gluten-free.", ["vegan", "gluten-free"], ["gluten-free"]),
    ("Món thuần chay.", ["vegan"], []),
    ("Ưu tiên món chay.", ["vegetarian"], []),
    ("I only want vegan and gluten-free dishes.", ["vegan", "gluten-free"], ["vegan", "gluten-free"]),
    ("I prefer vegetarian food, but must be gluten-free.", ["vegetarian", "gluten-free"], ["gluten-free"]),
    ("Món không chứa gluten.", ["gluten-free"], []),
    ("Món không gluten, ưu tiên thuần chay.", ["gluten-free", "vegan"], []),
    ("Món chay là bắt buộc.", ["vegetarian"], ["vegetarian"]),
    (unicodedata.normalize("NFD", "CHỈ MÓN THUẦN CHAY."), ["vegan"], ["vegan"]),
    ("Chị muốn ăn chay.", ["vegetarian"], []),
    ("Món chay hay nhất cho tôi.", ["vegetarian"], []),
    ("Gluten-free options only.", ["gluten-free"], ["gluten-free"]),
    ("Gluten-free is mandatory.", ["gluten-free"], ["gluten-free"]),
    ("I only want vegan food and am open to gluten-free options.", ["vegan", "gluten-free"], ["vegan"]),
    ("I want a vegan or gluten-free dish that must be vegetarian.", ["vegetarian"], ["vegetarian"]),
    ("Chỉ đề xuất món chay và không bắt buộc phải gluten-free.", ["vegetarian"], ["vegetarian"]),
    ("The food must not contain gluten.", ["gluten-free"], ["gluten-free"]),
    ("Món ăn bắt buộc không được chứa gluten.", ["gluten-free"], ["gluten-free"]),
    ("Chỉ đề xuất món không có gluten và tránh món chay.", ["gluten-free"], ["gluten-free"]),
    ("Must be vegan and gluten-free if available.", ["vegan", "gluten-free"], ["vegan"]),
])
def test_offline_parser_keeps_explicit_dietary_requirements_and_their_scope(query, soft, strict):
    parsed = resolve_dish_preferences(query, UserPreferences())
    assert parsed.dietary_preferences == soft
    assert (parsed.strict_constraints.dietary_preferences or []) == strict


@pytest.mark.parametrize("query", [
    "Không cần ăn chay.",
    "Không bắt buộc món vegan.",
    "Không phải món chay.",
    "Not vegan food.",
    "No need for gluten-free food.",
    "Non-vegetarian dish.",
    "Món chay hoặc món vegan.",
    "I want vegan or gluten-free food.",
    "Món cháy cạnh.",
    "I only want meals that are not strictly vegan.",
    "I prefer not to eat vegan food.",
    "Must be gluten-free, or vegetarian.",
    "Không cần ăn thuần chay.",
    "Please avoid gluten-free food.",
    "Không nhất thiết phải ăn chay.",
])
def test_negated_alternative_and_unrelated_words_do_not_require_a_diet(query):
    parsed = resolve_dish_preferences(query, UserPreferences())
    assert parsed.dietary_preferences == []
    assert parsed.strict_constraints.dietary_preferences is None


def test_hard_diet_does_not_make_a_later_soft_preference_mandatory():
    parsed = resolve_dish_preferences(
        "Chỉ đề xuất món chay; ưu tiên gluten-free.", UserPreferences())
    assert parsed.dietary_preferences == ["vegetarian", "gluten-free"]
    assert parsed.strict_constraints.dietary_preferences == ["vegetarian"]


def test_parser_preserves_structured_requirements_without_duplicates_or_input_mutation():
    original = UserPreferences(
        dietary_preferences=["gluten free"],
        strict_constraints=StrictConstraints(dietary_preferences=["vegan"], location="Hà Nội"))
    parsed = resolve_dish_preferences("Chỉ đề xuất món chay và gluten-free.", original)
    assert parsed.dietary_preferences == ["gluten free", "vegetarian"]
    assert parsed.strict_constraints.dietary_preferences == ["vegan", "vegetarian", "gluten-free"]
    assert parsed.strict_constraints.location == "Hà Nội"
    assert resolve_dish_preferences("Chỉ đề xuất món chay và gluten-free.", parsed) == parsed
    assert original.dietary_preferences == ["gluten free"]
    assert original.strict_constraints.dietary_preferences == ["vegan"]


@pytest.mark.parametrize("query", [
    "Chỉ đề xuất món chay.",
    "Món vegan, bắt buộc gluten-free.",
])
def test_free_runtime_carries_dietary_requests_through_to_candidate_filtering(monkeypatch, query):
    class Store:
        def has_collection(self, name):
            return False

        def search(self, kind, query, preferences, **kwargs):
            if kwargs["modality"] != "text":
                return []
            return [
                dict(id="meat", record=dict(vegetarian=False, vegan=False, gluten_free=True), distance=0.1),
                dict(id="unknown", record={}, distance=0.2),
                dict(id="verified", record=dict(vegetarian=True, vegan=True, gluten_free=True), distance=0.3),
            ]

    # Replace the disk/model boundary; keep the actual free-mode parser,
    # LangGraph retrieval node, ranking and dietary checks.
    monkeypatch.setattr("src.ui.chatbot.VectorStore.open", lambda path: Store())
    result = build_runtime(retrieval_only=True).recommend(query)
    assert result["status"] == "retrieval_only"
    assert [row["id"] for row in result["candidates"]] == ["verified"]
