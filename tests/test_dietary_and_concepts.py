import pytest

from src.agents.schemas import UserPreferences, StrictConstraints, Recommendation, RecommendationResponse
from src.retrieval.dietary import dietary_status, filter_dietary_candidates
from src.retrieval.external import deduplicate_candidates
from src.retrieval.ranking import rerank_candidates
from src.retrieval.search import build_where
from src.ui.chatbot import retrieve_candidates, format_workflow_result


@pytest.mark.parametrize("record,wanted,expected", [
    ({}, "vegetarian", None),
    ({"ingredients": ["rice", "tofu"]}, "vegan", None),
    ({"description": "vegetarian-looking salad"}, "vegetarian", None),
    ({"vegetarian": False}, "vegetarian", False),
    ({"vegetarian": False}, "vegan", False),
    ({"vegetarian": True}, "vegan", None),
    ({"dietary": "vegan"}, "vegetarian", True),
    ({"dietary": "VEGAN, gluten-free"}, "gluten free", True),
    ({"vegetarian": False, "dietary": "vegan"}, "vegetarian", False),
    ({"vegetarian": False, "vegan": True}, "vegan", False),
    ({"vegetarian": True}, "ăn chay", True),
    ({"vegetarian": True}, "peanut-free", None),
])
def test_dietary_uses_explicit_evidence_and_preserves_unknown(record, wanted, expected):
    assert dietary_status(record, wanted) is expected


def candidate(item_id, **record):
    return {"id": item_id, "record": record, "fusion_score": 1.0, "distance": 0.1,
            "document": item_id, "modality": "text"}


def test_soft_vegetarian_excludes_meat_and_marks_unknown_as_relaxed():
    ranked = rerank_candidates([candidate("beef", vegetarian=False), candidate("unknown")],
                               {"dietary_preferences": ["vegetarian"]})
    assert [r["id"] for r in ranked] == ["unknown"]
    assert ranked[0]["match_type"] == "relaxed"
    assert ranked[0]["dietary_unknown"] == ["vegetarian"]


def test_strict_dietary_requires_positive_evidence_for_every_restriction():
    rows = [candidate("unknown"), candidate("veg", vegetarian=True),
            candidate("both", vegetarian=True, gluten_free=True)]
    assert [r["id"] for r in filter_dietary_candidates(rows, [], ["vegetarian", "gluten-free"])] == ["both"]


def test_concept_dedup_keeps_best_photo_and_preserves_distinct_entities():
    rows = [candidate("photo1", entity_type="dish", concept_id="pho_bo"),
            candidate("photo2", entity_type="dish", concept_id="pho_bo"),
            candidate("photo3", entity_type="dish", concept_id="pho_ga"),
            candidate("recipe1", entity_type="recipe", concept_id="pho_bo", name="Recipe A"),
            candidate("recipe2", entity_type="recipe", concept_id="pho_bo", name="Recipe B"),
            candidate("venue1", name="Pho Place", source_url="https://a"),
            candidate("venue2", name="Pho Place", source_url="https://b")]
    assert [r["id"] for r in deduplicate_candidates(rows)] == ["photo1", "photo3", "recipe1", "recipe2", "venue1", "venue2"]


def test_local_dedup_happens_before_top_three_limit():
    class Store:
        def has_collection(self, _): return True
        def search(self, kind, query, preferences, **kwargs):
            if kwargs['modality'] != 'text': return []
            return [candidate("a", entity_type="dish", concept_id="pho_bo"),
                    candidate("b", entity_type="dish", concept_id="pho_bo"),
                    candidate("c", entity_type="dish", concept_id="pho_ga"),
                    candidate("d", entity_type="dish", concept_id="bun_cha")]
    result = retrieve_candidates(Store(), "món phở", UserPreferences())
    assert [r['id'] for r in result] == ['a', 'c', 'd']


def test_unknown_dietary_is_visible_in_user_result():
    result = {"status": "ok", "candidates": [{**candidate("x", name="Unknown dish"),
              "match_type": "relaxed", "dietary_unknown": ["vegetarian"]}],
              "recommendations": RecommendationResponse(recommendations=[Recommendation(candidate_id="x", reason="A possible option", rank=1)])}
    assert 'dietary suitability unverified: vegetarian' in format_workflow_result(result)


def test_real_chroma_filters_boolean_metadata_and_all_dietary_constraints(tmp_path):
    import chromadb
    from src.retrieval.vector_store import _metadata
    client = chromadb.PersistentClient(path=str(tmp_path / "dietary-index"))
    collection = client.get_or_create_collection("dietary-test")
    collection.upsert(ids=["unknown", "meat", "vegetarian", "both", "legacy-vegan", "legacy-combined"],
                      embeddings=[[1.0, 0.0]] * 6,
                      metadatas=[_metadata(r) for r in [{"name": "unknown"}, {"vegetarian": False}, {"vegetarian": True},
                                 {"vegetarian": True, "gluten_free": True}, {"dietary": "vegan"}, {"dietary": ["vegan", "gluten-free"]}]])
    where = build_where({"strict_constraints": {"dietary_preferences": ["vegetarian"]}}, strict_only=True)
    assert set(collection.get(where=where)["ids"]) == {"vegetarian", "both", "legacy-vegan", "legacy-combined"}
    where = build_where({"strict_constraints": {"dietary_preferences": ["vegetarian", "gluten-free"]}}, strict_only=True)
    assert set(collection.get(where=where)["ids"]) == {"both", "legacy-combined"}


def test_metadata_does_not_manufacture_positive_dietary_from_partial_ingredients():
    from src.retrieval.vector_store import _metadata
    assert 'vegetarian' not in _metadata({'name': 'Rice and tofu', 'ingredients': ['rice', 'tofu']})
    assert _metadata({'dietary': 'VEGAN, gluten-free'})['gluten_free'] is True


def test_strict_postcheck_rejects_unknown_and_conflicting_legacy_assertions():
    class Store:
        def has_collection(self, _): return True
        def search(self, kind, query, preferences, **kwargs):
            if kwargs['modality'] != 'text': return []
            # Pretend the database OR matched a contradictory old legacy tag.
            return [candidate('conflict', vegetarian=False, dietary='vegan'),
                    candidate('unknown'), candidate('verified', vegetarian=True)]
    rows = retrieve_candidates(Store(), 'món chay', UserPreferences(strict_constraints=StrictConstraints(dietary_preferences=['vegetarian'])))
    assert [r['id'] for r in rows] == ['verified']
