import unicodedata

import pytest

from src.agents.schemas import UserPreferences, StrictConstraints
from src.retrieval.ranking import rerank_candidates, DISH_WEIGHT
from src.ui.chatbot import retrieve_candidates, classify_intent


def dish(item_id, name, score=1.0, **metadata):
    return dict(id=item_id, fusion_score=score, record=dict(entity_type='dish', concept_id=item_id,
                name_vi=name, **metadata), document='Unrelated source metadata', distance=0.1, modality='text')


@pytest.mark.parametrize('name', ['Bún chả', 'Bún thịt nướng', 'Gỏi cuốn tôm thịt', 'Cơm tấm sườn', 'A newly catalogued dish'])
def test_whole_dish_name_uses_existing_dish_component_without_changing_semantic_score(name):
    rows = [dish('wrong', 'Other food'), dish('wanted', name, score=0.85)]
    before = rerank_candidates(rows, {})
    after = rerank_candidates(rows, {}, query='Món ' + name)
    assert before[0]['id'] == 'wrong' and after[0]['id'] == 'wanted'
    old = next(r for r in before if r['id'] == 'wanted')
    assert after[0]['ranking_score'] == pytest.approx(old['ranking_score'] + DISH_WEIGHT)
    assert after[0]['ranking_components']['semantic'] == old['ranking_components']['semantic']


@pytest.mark.parametrize('query', ['  MÓN   BÚN   CHẢ!!! ', 'Món bun cha', unicodedata.normalize('NFD', 'Món Bún chả'), 'Bún chả dish'])
def test_unicode_case_spacing_and_unambiguous_accentless_lookup(query):
    rows = rerank_candidates([dish('wanted', 'Bún chả')], {}, query=query)
    assert rows[0]['name_match'] is True


@pytest.mark.parametrize('query', ['Không ăn bún chả', 'Món bún chả cá', 'Món bún chả và phở bò',
                                  'Món tương tự bún chả', '- Bún chả', 'Món bún chả không thịt',
                                  'Bún chả hay cơm tấm?', 'Món noodles with pork'])
def test_partial_negated_comparison_and_descriptive_queries_keep_semantic_ranking(query):
    rows = [dish('winner', 'Other food'), dish('bun_cha', 'Bún chả', score=0.85)]
    before = rerank_candidates(rows, {})
    after = rerank_candidates(rows, {}, query=query)
    assert [(r['id'], r['ranking_score']) for r in after] == [(r['id'], r['ranking_score']) for r in before]
    assert not any(r['name_match'] for r in after)


def test_accentless_name_collision_between_concepts_is_not_resolved_arbitrarily():
    rows = [dish('one', 'Bún chả'), dish('two', 'Bún chá')]
    assert not any(r['name_match'] for r in rerank_candidates(rows, {}, query='Món bun cha'))
    assert {r['id'] for r in rerank_candidates(rows, {}, query='Món Bún chả') if r['name_match']} == {'one'}


def test_names_in_scope_or_description_do_not_count_as_dish_identity():
    row = dish('other', 'Other food', scope='Exclude Bún chả', description='Related to Bún chả')
    assert rerank_candidates([row], {}, query='Món Bún chả')[0]['name_match'] is False


def test_explicit_name_cannot_restore_known_dietary_conflict():
    rows = [dish('pork', 'Bún chả', vegetarian=False), dish('unknown', 'Other food')]
    ranked = rerank_candidates(rows, {'dietary_preferences': ['vegetarian']}, query='Món Bún chả')
    assert [r['id'] for r in ranked] == ['unknown']
    assert ranked[0]['match_type'] == 'relaxed' and not ranked[0]['name_match']


def test_named_lookup_keeps_strict_filter_and_concept_dedup_in_live_retrieval_path():
    class Store:
        def has_collection(self, name): return True
        def search(self, kind, query, preferences, **kwargs):
            assert kind == 'dish'
            assert kwargs['strict_only'] is True
            assert preferences == {'strict_constraints': {'dietary_preferences': ['vegetarian']}}
            if kwargs['modality'] != 'text': return []
            rows = [dish('forbidden', 'Bún chả', vegetarian=False),
                    dish('one', 'Verified option', vegetarian=True), dish('two', 'Verified option', vegetarian=True)]
            rows[-1]['record']['concept_id'] = 'one'
            return rows
    rows = retrieve_candidates(Store(), 'Món Bún chả', UserPreferences(strict_constraints=StrictConstraints(dietary_preferences=['vegetarian'])))
    assert [r['id'] for r in rows] == ['one']


def test_decomposed_vietnamese_query_routes_to_the_same_dish_branch():
    assert classify_intent(unicodedata.normalize('NFD', 'Món Bún chả')) == 'dish'
