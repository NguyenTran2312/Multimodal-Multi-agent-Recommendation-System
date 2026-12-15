"""Toy fixtures only; approved PF48 queries and labels are not regression inputs."""
import copy

import pytest

from evaluation.heldout48_postfix.benchmark import ExperimentStore, rank_summary, policy_checks


class Encoder:
    def __init__(self): self.calls=[]
    def embed_text(self,query): self.calls.append(query); return [1.,0.]
    def embed_texts(self,queries): self.calls.extend(queries); return [[1.,0.] for _ in queries]


class Collection:
    def __init__(self,rows): self.rows,self.calls=rows,[]
    def count(self):return len(self.rows)
    def get(self,**kw):
        self.calls.append(('get',copy.deepcopy(kw)))
        rows=[r for r in self.rows if not kw.get('ids') or r['id'] in kw['ids']]
        def matches(r,where):
            if not where:return True
            if '$and' in where:return all(matches(r,w) for w in where['$and'])
            field,condition=next(iter(where.items()));value=r['metadata'].get(field)
            return value in condition['$in'] if '$in' in condition else value==condition['$eq']
        rows=[r for r in rows if matches(r,kw.get('where'))]
        return {'ids':[r['id'] for r in rows],'metadatas':[r['metadata'] for r in rows],
                'documents':[r['document'] for r in rows]}
    def query(self,**kw):
        self.calls.append(('query',copy.deepcopy(kw)))
        rows=self.get(where=kw.get('where'))
        n=kw['n_results']
        return {'ids':[rows['ids'][:n]],'metadatas':[rows['metadatas'][:n]],
                'documents':[rows['documents'][:n]],'distances':[[.5]*len(rows['ids'][:n])]}


def item(i,**fields):return {'id':i,'metadata':{'id':i,**fields},'document':'toy-'+str(i)}


class Backend:
    def __init__(self):
        self.text_embedder,self.image_embedder=Encoder(),Encoder()
        self.collections={'dish_text':Collection([item('extra'),item('a'),item('b')]),
            'dish_image':Collection([item('b'),item('a')]),
            'restaurants_text':Collection([{'id':'7','metadata':{'id':7,'price':'$'},'document':'venue'}]),
            'restaurants_image':Collection([{'id':'7','metadata':{'id':7},'document':'venue-caption'}]),
            'recipes_text':Collection([item('1')]),'recipes_image':Collection([item('1')]),
            'review_text':Collection([])}


def test_ranking_scope_filters_before_search_and_has_stable_ties():
    backend=Backend();store=ExperimentStore(backend,'M',ranking_ids=['a','b'])
    rows=store.search('dish','toy',{},k=14,modality='text')
    assert [r['id'] for r in rows]==['a','b']
    query=next(kw for action,kw in backend.collections['dish_text'].calls if action=='query')
    assert query['where']=={'id':{'$in':['a','b']}} and query['n_results']==2


@pytest.mark.parametrize('method',['T','M','C'])
def test_policy_scope_preserves_all_collections_and_numeric_legacy_metadata_ids(method):
    store=ExperimentStore(Backend(),method,control_vectors={'a':[1.,0.],'b':[0.,1.]})
    assert store.collections['dish_text'].count()==3
    assert store.collections['dish_image'].count()==2
    assert store.has_collection('restaurants_text') and store.has_collection('recipes_text')
    assert [r['id'] for r in store.search('restaurants','toy',{},k=20,modality='text')]==['7']
    assert [r['id'] for r in store.search('recipes','toy',{},k=20,modality='text')]==['1']
    assert store.search('review','toy',{},k=20,modality='text')==[]


def test_text_method_skips_clip_entirely():
    backend=Backend();store=ExperimentStore(backend,'T')
    assert store.search('dish','toy',{},k=20,modality='image')==[]
    assert backend.image_embedder.calls==[]


def test_caption_control_only_uses_available_image_ids_and_same_hard_filters():
    backend=Backend();backend.collections['dish_image'].rows[0]['metadata']['price']='$$'
    backend.collections['dish_image'].rows[1]['metadata']['price']='$'
    store=ExperimentStore(backend,'C',control_vectors={'a':[1.,0.],'b':[0.,1.]})
    rows=store.search('dish','toy',{'strict_constraints':{'price':'$'}},strict_only=True,k=20,modality='image')
    assert [r['id'] for r in rows]==['a'] and rows[0]['distance']==0
    assert not any(action=='query' for action,_ in backend.collections['dish_image'].calls)
    rows=store.search('restaurants','toy',{},k=20,modality='image')
    assert [r['id'] for r in rows]==['7'] # Venue channel remains the stored caption encoding.


def test_missing_policy_collection_is_not_silently_scored_as_empty():
    with pytest.raises(ValueError):ExperimentStore(Backend(),'M').search('unknown','toy',{},modality='text')


def test_policy_checks_do_not_accept_an_empty_list_without_correct_status_and_message():
    label={'expected_decision':'insufficient_evidence','zero_candidates_required':True}
    check=policy_checks({'status':'no_match','candidates':[],'formatted_response':'no matches'},label)
    assert not check['structural_pass']
    check=policy_checks({'status':'insufficient_evidence','candidates':[],'formatted_response':'cannot verify protein'},label)
    assert check['structural_pass'] and check['content_review_required']


def test_control_target_missing_is_not_false_abstention():
    label={'expected_decision':'retrieval_only','zero_candidates_required':False,'acceptable_target_concepts':['target']}
    check=policy_checks({'status':'retrieval_only','candidates':[{'record':{'concept_id':'other'}}],
                         'formatted_response':'other'},label)
    assert not check['false_block'] and not check['target_found']


def test_rank_summary_preserves_unknown_denominator_and_cluster_pairing():
    cases=[{'id':'toy1','slice':'ranking','language':'en','intent_group':'pair'},
           {'id':'toy2','slice':'ranking','language':'vi','intent_group':'pair'},
           {'id':'toy3','slice':'ranking','language':'vi','intent_group':'unknown'}]
    qrels=[{'case_id':c['id'],'concept_id':k,'candidate_id':k,'proposed_label':v}
           for c in cases for k,v in [('a',2),('b','U' if c['id']=='toy3' else 0)]]
    outputs=[{'phase':'warm','repeat':0,'case_id':c['id'],'method':m,'status':'primary_raw_ranking',
              'candidates':[{'id':'a','record':{'concept_id':'a'}}]} for c in cases for m in ['T','M','C']]
    result=rank_summary(outputs,cases,qrels,seed=123)
    assert result['complete_case_ids']==['toy1','toy2']
    assert result['aggregate']['M']['ndcg3']==1
    assert result['paired_ndcg3']['M-T']['clusters']==1
    assert len(result['cases'])==9


def test_real_ephemeral_chroma_handles_full_scope_ids_and_caption_filters(tmp_path):
    import uuid
    import chromadb
    from src.retrieval.vector_store import VectorStore
    client=chromadb.EphemeralClient();collections={}
    try:
        for name,rows in Backend().collections.items():
            col=client.create_collection('pf48-toy-'+uuid.uuid4().hex)
            if rows.rows:
                col.upsert(ids=[r['id'] for r in rows.rows],embeddings=[[1.,0.]]*len(rows.rows),
                    metadatas=[{**r['metadata'],'price':'$'} for r in rows.rows],documents=[r['document'] for r in rows.rows])
            collections[name]=col
        # Newly upserted toy HNSW records can lag metadata visibility briefly.
        # Prepare the native fixture before testing adapters; real runs copy an existing index.
        import time
        for name,col in collections.items():
            if not col.count():continue
            probes=[({'price':{'$eq':'$'}},set(col.get()['ids']))]
            if name.startswith('dish_'):probes.append(({'id':{'$in':['a','b']}},{'a','b'}))
            for where,expected in probes:
                consecutive=0
                for _ in range(20):
                    try:
                        visible=col.query(query_embeddings=[[1.,0.]],n_results=col.count(),
                            where=where,include=['distances'])
                        consecutive=consecutive+1 if set(visible['ids'][0])==expected else 0
                    except chromadb.errors.InternalError:
                        # Native HNSW/metadata ingestion readiness, never an adapter retry.
                        consecutive=0
                    if consecutive==2:break
                    time.sleep(.05)
                assert consecutive==2, 'Toy filtered native index not ready'
        backend=VectorStore(tmp_path,client,Encoder(),Encoder(),collections)
        store=ExperimentStore(backend,'C',control_vectors={'a':[1.,0.],'b':[0.,1.]})
        assert len(store.collections)==7
        assert store.search('restaurants','toy',{},k=20,modality='text')[0]['record']['id']==7
        assert [r['id'] for r in store.search('dish','toy',{'strict_constraints':{'price':'$'}},
            k=20,modality='image',strict_only=True)]==['a','b']
        primary=ExperimentStore(backend,'M',ranking_ids=['a','b'])
        assert [r['id'] for r in primary.search('dish','toy',{},k=14,modality='text')]==['a','b']
    finally:
        for col in collections.values():client.delete_collection(col.name)
