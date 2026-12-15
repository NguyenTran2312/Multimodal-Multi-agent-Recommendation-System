import pytest

from src.agents.schemas import UserPreferences, StrictConstraints
from src.data.models import FoodDocument
from src.retrieval.dish_constraints import resolve_dish_preferences, attribute_status
from src.retrieval.ranking import preference_score
from src.retrieval.search import build_where
from src.ui.chatbot import retrieve_candidates


@pytest.mark.parametrize('query,expected', [
    ('Gợi ý món dạng cuốn cho bữa ăn nhẹ; ưu tiên ăn nguội.', {'dish_form':'roll'}),
    ('Chỉ đề xuất món dạng cuốn và bắt buộc được phục vụ nguội.', {'dish_form':'roll','serving_temperature':'cold'}),
    ('Tôi muốn một món nước nóng, dạng sợi; ưu tiên vị thanh.', {'dish_form':'soup','serving_temperature':'hot'}),
    ('Tôi muốn món nước, bắt buộc được xác nhận là ít cay.', {'dish_form':'soup','low_spice_confirmed':True}),
    ('Tôi chỉ muốn sushi nigiri; không thay bằng món khác.', {'requested_dish':'sushi nigiri'}),
    ('I only want another uncatalogued dish; no substitutes.', {'requested_dish':'another uncatalogued dish'}),
])
def test_generic_explicit_requirements_are_resolved_without_query_ids(query, expected):
    actual = resolve_dish_preferences(query, UserPreferences()).strict_constraints.model_dump(exclude_none=True)
    assert actual == expected


def test_soft_cold_and_light_meal_are_not_turning_into_hard_temperature():
    actual = resolve_dish_preferences('Gợi ý món dạng cuốn cho bữa ăn nhẹ; ưu tiên ăn nguội.', UserPreferences())
    assert actual.serving_temperature == 'cold' and actual.light_meal_fit is True
    assert actual.strict_constraints.serving_temperature is None


@pytest.mark.parametrize('query', ['Không muốn món dạng cuốn', 'Tôi muốn món nước hoặc món dạng cuốn',
                                  'Không bắt buộc ít cay', 'Ưu tiên dạng cuốn',
                                  'Tôi không muốn một món dạng cuốn',
                                  'Tôi muốn món nước nóng hoặc món dạng cuốn',
                                  'Tôi muốn món nước nóng hoặc món nước nguội'])
def test_negations_alternatives_and_soft_form_do_not_create_strict_requirements(query):
    assert resolve_dish_preferences(query, UserPreferences()).strict_constraints.model_dump(exclude_none=True) == {}


def test_existing_explicit_structured_constraints_are_not_silently_replaced():
    actual = resolve_dish_preferences('Gợi ý món dạng cuốn', UserPreferences(strict_constraints=StrictConstraints(dish_form='soup')))
    assert actual.strict_constraints.dish_form == 'soup'


@pytest.mark.parametrize('temperature,expected', [('room_temperature',True),('cold',True),('hot',False),('warm',False),('mixed',False),(None,None)])
def test_cold_includes_room_temperature_but_not_unknown_or_warm(temperature, expected):
    assert attribute_status({'serving_temperature':temperature}, 'serving_temperature', 'cold') is expected


def test_low_spice_is_not_inferred_from_spicy_false_or_ingredients():
    assert attribute_status({'spicy':False,'ingredients':['rice']}, 'low_spice_confirmed', True) is None


def test_soft_preference_score_requires_positive_evidence():
    prefs={'serving_temperature':'cold','light_meal_fit':True}
    assert preference_score({}, prefs)==0
    assert preference_score({'serving_temperature':'room_temperature','light_meal_fit':True}, prefs)==1


def row(item_id, **record):
    return dict(id=item_id, record={'entity_type':'dish', **record}, distance=0.1, modality='text', document=item_id)


def test_roll_and_cold_are_enforced_even_if_store_ignores_where():
    class Store:
        def has_collection(self, _): return True
        def search(self, kind, query, preferences, **kwargs):
            assert preferences['strict_constraints']=={'dish_form':'roll','serving_temperature':'cold'}
            if kwargs['modality']!='text': return []
            return [row('soup',concept_id='soup',is_soup=True,dish_form='noodle_soup',serving_temperature='hot'),
                    row('unknown',concept_id='roll1',dish_form='roll'),
                    row('good',concept_id='roll2',dish_form='roll',serving_temperature='room_temperature')]
    result=retrieve_candidates(Store(), 'Chỉ đề xuất món dạng cuốn và bắt buộc được phục vụ nguội.', UserPreferences())
    assert [r['id'] for r in result]==['good']


def test_exact_only_unknown_dish_cannot_fall_back_or_call_web():
    class Store:
        def has_collection(self, _): return True
        def search(self, *args, **kwargs):
            return [row('other',concept_id='other',name_vi='Phở bò')]
    class Web:
        def search(self, *args, **kwargs): raise AssertionError('Exact-only no-match must not call web fallback')
    assert retrieve_candidates(Store(), 'Tôi chỉ muốn sushi nigiri; không thay bằng món khác.', UserPreferences(), web_search_client=Web())==[]
    assert retrieve_candidates(Store(), 'Tôi chỉ muốn bánh tưởng tượng; không thay bằng món khác.', UserPreferences(), web_search_client=Web())==[]


def test_exact_only_existing_name_survives_and_preserves_dietary_constraints():
    class Store:
        def has_collection(self, _): return True
        def search(self,*args,**kwargs):
            return [row('beef',concept_id='pho_bo',name_vi='Phở bò',vegetarian=False),
                    row('roll',concept_id='roll',name_vi='Gỏi cuốn')]
    assert retrieve_candidates(Store(), 'Tôi chỉ muốn phở bò; không thay bằng món khác.', UserPreferences())[0]['id']=='beef'
    assert retrieve_candidates(Store(), 'Tôi chỉ muốn phở bò; không thay bằng món khác.', UserPreferences(strict_constraints=StrictConstraints(dietary_preferences=['vegetarian'])))==[]


def test_real_chroma_hard_filter_uses_positive_temperature_and_form(tmp_path):
    import chromadb
    collection=chromadb.PersistentClient(path=str(tmp_path/'form-index')).get_or_create_collection('forms')
    collection.upsert(ids=['hot','unknown','cold','room'],embeddings=[[1.,0.]]*4,
        metadatas=[{'dish_form':'roll','serving_temperature':'hot'}, {'dish_form':'roll'},
                   {'dish_form':'roll','serving_temperature':'cold'}, {'dish_form':'roll','serving_temperature':'room_temperature'}])
    where=build_where({'strict_constraints':{'dish_form':'roll','serving_temperature':'cold'}},strict_only=True)
    assert set(collection.get(where=where)['ids'])=={'cold','room'}


def test_recipe_profile_has_no_implied_image_or_calories():
    doc=FoodDocument(id='r',entity_type='dish',source_dataset='recipe facts',source_id='source',
        recipe_profile_id='r',evidence_scope='recipe_version',serving_temperature='room_temperature',light_meal_fit=True)
    assert doc.image_path is None and doc.spicy is None and doc.low_spice_confirmed is None


def test_empty_optional_strings_do_not_create_preference_mismatches():
    from src.retrieval.ranking import preference_mismatches
    assert preference_mismatches({}, {'budget':'', 'location':'', 'atmosphere':[]})==[]
