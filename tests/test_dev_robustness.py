"""Visible dev regressions and synthetic evidence; no frozen heldout queries."""
import copy
import json
from pathlib import Path

import pytest

from src.agents.schemas import StrictConstraints, UserPreferences
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.ui.chatbot import retrieve_candidates, format_workflow_result, classify_intent
from src.workflow.recommendation import RecommendationWorkflow, CompiledGraphWorkflow, build_recommendation_graph

DEV = json.loads((Path(__file__).parents[1] / 'evaluation/dev_robustness/v1/cases.json').read_text(encoding='utf-8'))['cases']


def row(item_id='dev-food', **fields):
    return {'id': item_id, 'distance': .1, 'document': 'Synthetic fixture', 'modality': 'text',
            'record': {'id': item_id, 'entity_type': 'dish', 'concept_id': item_id,
                       'name': 'Synthetic rice wrap', 'dish_form': 'roll', **fields}}


class Store:
    def __init__(self, rows=None): self.rows, self.calls = rows if rows is not None else [row()], []
    def has_collection(self, name): return name in {'dish_text', 'dish_image'}
    def search(self, kind, query, prefs, **kwargs):
        self.calls.append((kind, prefs))
        return copy.deepcopy(self.rows) if kwargs['modality']=='text' else []


def runtime(store, compiled=True, extractor=None):
    def forbidden(*args, **kwargs): raise AssertionError('No agents permitted on a blocked request')
    workflow = RecommendationWorkflow(preference_extractor=extractor or (lambda q: resolve_dish_preferences(q, UserPreferences())),
        retrieve=lambda q,p,**kw: retrieve_candidates(store,q,p,**kw),
        profile_agent=forbidden, trend_agent=forbidden, style_agent=forbidden,
        nutrition_agent=forbidden, recommender=forbidden)
    return CompiledGraphWorkflow(build_recommendation_graph(workflow), retrieval_only=True) if compiled else workflow


@pytest.mark.parametrize('case', DEV, ids=lambda c:c['id'])
def test_new_dev_requests_follow_expected_policy(case):
    result = runtime(Store()).recommend(case['query'])
    assert result['status'] == case['expected']
    if case['expected'] in {'insufficient_evidence', 'needs_clarification', 'no_match'}:
        assert result['candidates'] == []
        text = format_workflow_result(result)
        assert text and 'Synthetic' not in text
    if 'reason' in case:
        assert result['policy_diagnostics']['reason'] == case['reason']


@pytest.mark.parametrize('compiled', [False,True])
def test_clarification_precedes_extraction_retrieval_and_agents(compiled):
    store = Store()
    def forbidden(q): raise AssertionError('Cannot use a paid parser before resolving missing image')
    result = runtime(store,compiled,extractor=forbidden).recommend('Match a dish to the attached photograph.')
    assert result['status']=='needs_clarification'
    assert result['candidates']==[] and not store.calls
    assert 'image' in format_workflow_result(result).lower() or 'photo' in format_workflow_result(result).lower()


@pytest.mark.parametrize('compiled', [False,True])
def test_missing_evidence_stops_both_workflows_before_agents(compiled):
    result = runtime(Store(),compiled).recommend('A dish must provide at least 29 g protein per serving.')
    assert result['status']=='insufficient_evidence'
    assert 'protein' in format_workflow_result(result).lower()


@pytest.mark.parametrize('query,field,value', [
    ('A dish with at least 36 g protein per serving.', 'min_protein_g_per_serving',36.),
    ('Món có protein ít nhất 27 gram mỗi phần.', 'min_protein_g_per_serving',27.),
    ('A meal under 81,000 VND per portion.', 'max_price_vnd_per_serving',81000.),
    ('Món giá tối đa 63.000 đồng một suất.', 'max_price_vnd_per_serving',63000.),
    ('A verified almond-free dish.', 'allergen_free',['almond']),
    ('Món không chứa đậu nành đã xác minh.', 'allergen_free',['soy']),
])
def test_generic_new_requirements_are_structured_without_case_ids(query,field,value):
    prefs=resolve_dish_preferences(query,UserPreferences())
    assert getattr(prefs.strict_constraints,field,None)==value


@pytest.mark.parametrize('query', [
    'Prefer a meal with at least 36 g protein if possible.',
    'Ưu tiên món giá dưới 63.000 đồng nếu có.',
    'No protein minimum is required; suggest lunch.',
    'I do not require an almond-free dish.',
])
def test_soft_and_negated_evidence_requests_are_not_hard(query):
    strict=resolve_dish_preferences(query,UserPreferences()).strict_constraints.model_dump(exclude_none=True)
    assert not any(k in strict for k in ['min_protein_g_per_serving','max_price_vnd_per_serving','allergen_free'])


def evidence_record(kind, **fields):
    return row('verified', **{kind+'_verified':True,kind+'_evidence_source':'https://example.test/dev-source',
                            kind+'_evidence_record_id':'verified',**fields})


def test_verified_protein_passes_but_unknown_and_wrong_units_do_not():
    good=evidence_record('protein',protein_g_per_serving=40.,protein_unit='g/serving')
    bad=evidence_record('protein',protein_g_per_serving=400.,protein_unit='g/100g');bad['id']='bad'
    store=Store([row(),bad,good])
    out=retrieve_candidates(store,'A meal with at least 32 g protein per serving.',UserPreferences())
    assert [r['id'] for r in out]==['verified']


@pytest.mark.parametrize('change', [
    {'protein_verified':False}, {'protein_evidence_source':''}, {'protein_evidence_record_id':'another-variant'},
    {'protein_g_per_serving':float('nan')}, {'protein_g_per_serving':True}, {'protein_unit':'g/100g'},
])
def test_invalid_or_other_record_evidence_is_never_admitted(change):
    good=evidence_record('protein',protein_g_per_serving=45.,protein_unit='g/serving')
    good['record'].update(change)
    result=runtime(Store([good])).recommend('A meal with at least 33 g protein per serving.')
    assert result['status']=='insufficient_evidence' and not result['candidates']


def test_verified_but_insufficient_protein_is_no_match_not_unknown():
    low=evidence_record('protein',protein_g_per_serving=10.,protein_unit='g/serving')
    assert runtime(Store([low])).recommend('At least 37 g protein per serving in a meal.')['status']=='no_match'


def test_complete_allergen_declaration_is_required_not_ingredient_omission():
    partial=evidence_record('allergen',soy_free_verified=True,ingredients_complete=False,ingredients=['rice'])
    out=runtime(Store([partial])).recommend('A verified soy-free meal with a complete ingredient list.')
    assert out['status']=='insufficient_evidence'
    complete=copy.deepcopy(partial);complete['record']['ingredients_complete']=True
    assert [r['id'] for r in retrieve_candidates(Store([complete]),'A verified soy-free dish.',UserPreferences())]==['verified']


def test_numeric_price_requires_currency_basis_and_same_record_provenance():
    good=evidence_record('price',price_vnd_per_serving=60000.,price_currency='VND',price_basis='serving')
    wrong=copy.deepcopy(good);wrong['record']['price_currency']='USD'
    assert runtime(Store([wrong])).recommend('A meal under 74000 VND per serving.')['status']=='insufficient_evidence'
    assert [r['id'] for r in retrieve_candidates(Store([good]),'A meal under 74000 VND per serving.',UserPreferences())]==['verified']


def test_pickup_address_requires_verified_location_not_name_or_caption():
    good=evidence_record('pickup',pickup_address='42 Example Street',pickup_location='District 8')
    result=retrieve_candidates(Store([good]),'A dish with a verified pickup address in District 8.',UserPreferences())
    assert [r['id'] for r in result]==['verified']
    wrong=copy.deepcopy(good);wrong['record']['pickup_location']='District 18'
    assert runtime(Store([wrong])).recommend('A dish with a verified pickup address in District 8.')['status']=='no_match'


def test_evidence_filter_happens_before_top3_and_concept_dedup():
    good=evidence_record('protein',protein_g_per_serving=41.,protein_unit='g/serving')
    wrong=copy.deepcopy(good);wrong['id']='unverified';wrong['record']['protein_verified']=False
    candidates=[wrong]+[row('unknown-'+str(n)) for n in range(4)]+[good]
    assert [r['id'] for r in retrieve_candidates(Store(candidates),'A dish with at least 35 g protein per serving.',UserPreferences())]==['verified']


@pytest.mark.parametrize('query', [
    'Suggest food similar to the attached photo.',
    'Đề xuất món giống ảnh đính kèm giúp tôi.',
])
def test_provided_image_removes_only_missing_image_clarification(query):
    # Empty store avoids decoding artificial image bytes; the existing image pipeline owns decoding.
    result=runtime(Store([])).recommend(query,query_image=object())
    assert result['status']=='no_match'


@pytest.mark.parametrize('query', [
    'Find food near me in Hue.',
    'I do not want my last order; recommend a meal.',
    'Gợi ý một món dạng cuốn.',
])
def test_available_location_negation_and_standalone_requests_do_not_clarify(query):
    assert runtime(Store()).recommend(query)['status']=='retrieval_only'


def test_exact_only_target_does_not_convert_alternatives_into_one_name():
    prefs=resolve_dish_preferences('Only a salad or a soup; no replacements.',UserPreferences())
    assert prefs.strict_constraints.requested_dish is None


@pytest.mark.parametrize('query', ["I don't need an almond-free meal.", 'Not a soy-free dish; recommend lunch.'])
def test_negated_allergen_need_does_not_become_a_restriction(query):
    assert resolve_dish_preferences(query,UserPreferences()).strict_constraints.allergen_free is None


def test_hard_protein_requirement_is_not_lost_to_trailing_soft_preference():
    query='A meal with at least 38 g protein per serving, preferably warm.'
    assert resolve_dish_preferences(query,UserPreferences()).strict_constraints.min_protein_g_per_serving==38.


@pytest.mark.parametrize('query', [
    'A dish with at least 30 g protein per 100 g.',
    'A dish costing under 12 USD per serving.',
])
def test_unsupported_numeric_units_do_not_silently_drop_a_hard_requirement(query):
    misleading=evidence_record('protein',protein_g_per_serving=45.,protein_unit='g/serving')
    result=runtime(Store([misleading])).recommend(query)
    assert result['status']=='insufficient_evidence'
    assert result['candidates']==[]


def test_negated_history_does_not_hide_a_separate_missing_photo():
    query="I do not want my last order, suggest a meal like the attached photograph."
    result=runtime(Store()).recommend(query)
    assert result['status']=='needs_clarification'
    assert result['policy_diagnostics']['reason']=='missing_image'


def test_price_upper_bound_is_strict_for_under_and_inclusive_for_at_most():
    good=evidence_record('price',price_vnd_per_serving=60000.,price_currency='VND',price_basis='serving')
    assert runtime(Store([good])).recommend('A meal under 60000 VND per serving.')['status']=='no_match'
    assert retrieve_candidates(Store([good]),'A meal at most 60000 VND per serving.',UserPreferences())


def test_explicit_conflicting_allergen_ingredient_overrides_free_assertion():
    conflicting=evidence_record('allergen',soy_free_verified=True,ingredients_complete=True,ingredients=['rice', 'soy'])
    result=runtime(Store([conflicting])).recommend('A verified soy-free meal.')
    assert not result['candidates'] and result['status']=='no_match'


@pytest.mark.parametrize('change', [{'pickup_address':123}, {'pickup_location':123}])
def test_invalid_pickup_metadata_is_unknown_not_a_verified_address(change):
    good=evidence_record('pickup',pickup_address='42 Example Street',pickup_location='District 8')
    good['record'].update(change)
    assert runtime(Store([good])).recommend('Food with a verified pickup address in District 8.')['status']=='insufficient_evidence'


def test_context_location_does_not_accept_temporal_at_the_moment_as_an_address():
    result=runtime(Store()).recommend('Find food near me at the moment.')
    assert result['status']=='needs_clarification'


def test_evidence_message_uses_query_language_without_internal_property_names():
    text=format_workflow_result(runtime(Store()).recommend('A dish with at least 39 g protein per serving.'))
    assert 'mỗi phần' not in text and 'min_protein' not in text


def test_workflow_boundary_checks_evidence_from_alternative_retrievers():
    def forbidden(*a,**kw): raise AssertionError('Agents must not run on unverified alternative retrieval')
    workflow=RecommendationWorkflow(preference_extractor=lambda q:UserPreferences(), retrieve=lambda *a,**kw:[row()],
        profile_agent=forbidden,trend_agent=forbidden,style_agent=forbidden,nutrition_agent=forbidden,recommender=forbidden)
    assert workflow.recommend('A dish with at least 42 g protein per serving.')['status']=='insufficient_evidence'


def test_metadata_record_identity_cannot_conflict_with_evidence_identity():
    good=evidence_record('protein',protein_g_per_serving=45.,protein_unit='g/serving')
    good['record']['id']='different-photo'
    assert runtime(Store([good])).recommend('A dish with at least 42 g protein per serving.')['status']=='insufficient_evidence'


def test_soy_free_sauce_name_is_not_positive_evidence_of_soy_presence():
    good=evidence_record('allergen',soy_free_verified=True,ingredients_complete=True,ingredients=['soy-free sauce'])
    assert retrieve_candidates(Store([good]),'A verified soy-free dish.',UserPreferences())


@pytest.mark.parametrize('query,expected', [
    ('Only a restaurant option; no substitutes.', 'restaurant'),
    ('Only a recipe; no replacements.', 'recipe'),
])
def test_explicit_venue_or_recipe_is_not_treated_as_a_dish_name(query,expected):
    assert classify_intent(query)==expected
    assert resolve_dish_preferences(query,UserPreferences()).strict_constraints.requested_dish is None


@pytest.mark.parametrize('query', [
    'Prefer a warm dish and it must be soy-free.',
    'Ưu tiên món ấm và bắt buộc không chứa đậu nành.',
    'Prefer lunch and it must contain at least 44 g protein per serving.',
])
def test_explicit_mandatory_clause_survives_an_independent_soft_clause(query):
    assert runtime(Store()).recommend(query)['status']=='insufficient_evidence'


@pytest.mark.parametrize('query', [
    'A dish under 50000 VND per 100 g.',
    'Món giá tối đa 70.000 đồng mỗi kg.',
    'A dish under 50000 VND/100g.',
    'A dish with at least 30 g protein/100g.',
])
def test_evidence_cannot_be_transferred_between_serving_and_weight_bases(query):
    good=evidence_record('price',price_vnd_per_serving=40000.,price_currency='VND',price_basis='serving')
    good['record'].update(protein_verified=True,protein_evidence_source='https://example.test/dev-source',
        protein_evidence_record_id='verified',protein_g_per_serving=45.,protein_unit='g/serving')
    result=runtime(Store([good])).recommend(query)
    assert result['status']=='insufficient_evidence'
    assert result['policy_diagnostics']['reason']=='unsupported_evidence_basis'


@pytest.mark.parametrize('query', [
    'Find a dish near me that is rich in protein.',
    'Tìm món gần tôi giàu protein và ít chất béo.',
])
def test_relative_food_description_does_not_supply_the_missing_location(query):
    result=runtime(Store()).recommend(query)
    assert result['status']=='needs_clarification'
    assert result['policy_diagnostics']['reason']=='missing_location'


def test_dev_queries_are_disjoint_from_frozen_queries_and_artifacts_are_not_used_for_predictions():
    # Read only for exact-duplicate audit, not labels, expected behavior or retrieval.
    frozen=json.loads((Path(__file__).parents[1]/'evaluation/heldout30/frozen_v1/cases.json').read_text(encoding='utf-8'))['cases']
    normalize=lambda s:' '.join(s.casefold().split())
    assert not ({normalize(c['query']) for c in DEV}&{normalize(c['query']) for c in frozen})
