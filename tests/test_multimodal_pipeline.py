from functools import partial

import pytest
from PIL import Image

from src.agents.schemas import UserPreferences, Recommendation, RecommendationResponse
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.retrieval.image_query import ImageQueryClarification
from src.retrieval.vector_store import VectorStore
from src.ui.chatbot import retrieve_candidates,handle_message,create_app
from src.workflow.recommendation import RecommendationWorkflow,CompiledGraphWorkflow,build_recommendation_graph


def candidate(cid,item_id=None,form='noodle_soup',**attrs):
    return dict(id=item_id or cid,record=dict(concept_id=cid,entity_type='dish',name=cid,
        dish_form=form,is_soup=form=='noodle_soup',**attrs),distance=0.1,modality='image')


class Collection:
    def get(self,**kwargs):
        return {'metadatas':[{'concept_id':'query_dish','name':'query dish'},
                             {'concept_id':'alternative','name':'alternative'}]}


class Store:
    def __init__(self,rows):
        self.rows=rows;self.calls=[];self.collections={'dish_image':Collection()}
        from src.retrieval.image_query import FORM_PROMPTS
        class FormEmbedder:
            def embed_images(self,images):return [[1.,0.]]
            def embed_text(self,prompt):return [1.,0.] if prompt in FORM_PROMPTS['noodle_soup'] else [0.,1.]
        self.image_embedder=FormEmbedder()
    def has_collection(self,name):return name=='dish_image'
    def search(self,kind,query,preferences,**kwargs):
        self.calls.append((query,preferences,kwargs))
        return [dict(r,modality=kwargs['modality']) for r in self.rows]


def graph_workflow(retrieve,*,retrieval_only=False):
    def disabled(*args,**kwargs):raise AssertionError('agent must not run')
    workflow=RecommendationWorkflow(preference_extractor=lambda q:UserPreferences(),retrieve=retrieve,
        profile_agent=disabled,trend_agent=disabled,style_agent=disabled,nutrition_agent=disabled,recommender=disabled)
    return CompiledGraphWorkflow(build_recommendation_graph(workflow),retrieval_only=retrieval_only)


def test_vector_store_embeds_pixels_not_text(tmp_path):
    calls={}
    class Embedder:
        def embed_images(self,images):
            calls['pixels']=images[0].getpixel((0,0));return [[1.,0.]]
        def embed_text(self,text):raise AssertionError('caption substitution')
    class QueryCollection:
        def query(self,**kwargs):
            calls['query']=kwargs;return {'ids':[[]]}
    store=VectorStore(tmp_path,None,None,Embedder(),{'dish_image':QueryCollection()})
    store.search('dish','ignored caption',{},modality='image',query_image=Image.new('RGB',(4,4),'red'))
    assert calls['pixels']==(255,0,0)
    assert calls['query']['query_embeddings']==[[1.,0.]]
    with pytest.raises(ValueError,match='modality=image'):
        store.search('dish','',{},modality='text',query_image=Image.new('RGB',(1,1)))


def test_image_only_skips_text_and_propagates_pixels():
    image=Image.new('RGB',(4,4))
    store=Store([candidate('a')])
    rows=retrieve_candidates(store,'',UserPreferences(),query_image=image)
    assert rows[0]['record']['concept_id']=='a'
    assert len(store.calls)==1 and store.calls[0][2]['query_image'] is image
    assert store.calls[0][2]['modality']=='image'


def test_combined_uses_both_modalities_and_requires_same_variant_image():
    class Mixed(Store):
        def search(self,kind,query,preferences,**kwargs):
            self.calls.append(kwargs)
            return [candidate('recipe_only')] if kwargs['modality']=='text' else [candidate('photo')]
    store=Mixed([])
    rows=retrieve_candidates(store,'Món gần ảnh này',UserPreferences(),query_image=Image.new('RGB',(4,4)))
    assert {x['modality'] for x in store.calls}=={'text','image'}
    assert [r['id'] for r in rows]==['photo']


def test_exclusion_requires_confirmation_not_nearest_neighbor_guess():
    store=Store([candidate('alternative'),candidate('query_dish')])
    with pytest.raises(ImageQueryClarification) as error:
        retrieve_candidates(store,'Tôi muốn một món khác món trong ảnh, nhưng vẫn là món dạng sợi.',
                            UserPreferences(),query_image=Image.new('RGB',(4,4)))
    assert error.value.details['reason']=='image_identity_confirmation_required'
    assert error.value.details['suggestions'][0]['concept_id']=='alternative'
    assert not error.value.details['identity_confirmed']


def test_confirmed_exclusion_removes_all_variants_and_enforces_form_without_trusting_store():
    store=Store([candidate('query_dish','v1'),candidate('query_dish','v2'),
                 candidate('alternative'),candidate('rice',form='rice'),candidate('unknown',form=None)])
    rows=retrieve_candidates(store,'Tôi muốn một món khác món trong ảnh, nhưng vẫn là món dạng sợi.',
                             UserPreferences(),query_image=Image.new('RGB',(4,4)),confirmed_image_concept='query_dish')
    assert [r['record']['concept_id'] for r in rows]==['alternative']
    assert store.calls[0][1]['strict_constraints']['excluded_concept_id']=='query_dish'
    with pytest.raises(ValueError,match='không có trong gallery'):
        retrieve_candidates(store,'Món khác món trong ảnh',UserPreferences(),
                            query_image=Image.new('RGB',(4,4)),confirmed_image_concept='invented')


def test_cold_image_requirement_excludes_unknown_and_hot_no_external_substitute():
    store=Store([candidate('hot',serving_temperature='hot'),candidate('unknown')])
    class Web:
        def search(self,*args,**kwargs):raise AssertionError('no image-grounded web fallback')
    assert retrieve_candidates(store,'Món gần ảnh, bắt buộc ăn nguội',UserPreferences(),
        query_image=Image.new('RGB',(4,4)),web_search_client=Web())==[]


def test_new_preferences_preserve_soft_soup_and_do_not_negate_exclusion():
    p=resolve_dish_preferences('Gợi ý món gần ảnh; ưu tiên món nước.',UserPreferences())
    assert p.dish_form=='soup' and p.strict_constraints.dish_form is None
    p=resolve_dish_preferences('Tôi không muốn một món khác món trong ảnh.',UserPreferences())
    assert p.strict_constraints.different_from_image is None


def test_same_graph_passes_image_and_interrupts_before_paid_agents():
    seen={}
    image=Image.new('RGB',(4,4))
    def retrieve(q,p,**kwargs):
        seen.update(kwargs);kwargs['image_diagnostics']['input_type']='combined'
        return [candidate('a')]
    runtime=graph_workflow(retrieve,retrieval_only=True)
    result=runtime.recommend('Món gần ảnh',query_image=image)
    assert seen['query_image'] is image and result['status']=='retrieval_only'
    assert result['image_diagnostics']['input_type']=='combined'
    assert set(runtime.graph.nodes)=={'__start__','extract','retrieve','profile','trends','style','nutrition','final'}


@pytest.mark.parametrize('retrieval_only',[False,True])
def test_clarification_survives_graph_and_skips_all_agents(retrieval_only):
    def retrieve(*args,**kwargs):raise ImageQueryClarification('confirm dish',{'reason':'uncertain'})
    runtime=graph_workflow(retrieve,retrieval_only=retrieval_only)
    result=runtime.recommend('',query_image=Image.new('RGB',(4,4)))
    assert result['status']=='needs_clarification' and result['candidates']==[]


def test_handler_routes_multimodal_and_ui_has_image_input():
    seen={}
    class Runtime:
        image_concepts={'a':'A'}
        def recommend(self,q,**kwargs):
            seen.update(query=q,**kwargs)
            return dict(status='no_match',candidates=[])
    runtime=Runtime()
    handle_message({'text':'test','files':[{'path':'local.png'}]},runtime,'a')
    assert seen==dict(query='test',query_image='local.png',confirmed_image_concept='a')
    assert 'một ảnh' in handle_message({'text':'','files':['a','b']},runtime)
    app=create_app(runtime)
    assert any(c['type']=='multimodaltextbox' for c in app.config['components'])
    app.close()
