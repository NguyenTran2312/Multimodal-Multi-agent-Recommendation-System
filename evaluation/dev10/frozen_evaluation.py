"""Evaluation protocol helpers; never supplied to production ranking or models."""
from src.agents.schemas import UserPreferences
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.ui.chatbot import retrieve_candidates
from src.workflow.recommendation import RecommendationWorkflow,CompiledGraphWorkflow,build_recommendation_graph
from src.retrieval.vector_store import VectorStore
from evaluation.dev10.evaluate import ranking_metrics


class ReadOnlyPool:
    """Filter candidate IDs in Chroma BEFORE ranking, without modifying data.

    IDs are present as scalar metadata in the existing index. Actual embedding
    models, query vector computation and Chroma distances are unchanged.
    """
    def __init__(self,collection,allowed_ids):
        self.collection=collection
        rows=collection.get(ids=sorted(allowed_ids),include=['metadatas'])
        assert all(m.get('id')==item_id for m,item_id in zip(rows['metadatas'],rows['ids']))
        self.ids=sorted(rows['ids'])
    def where(self,existing):
        own={'id':{'$in':self.ids or ['__empty_frozen_pool__']}}
        return {'$and':[own,existing]} if existing else own
    def query(self,**kwargs):
        kwargs['where']=self.where(kwargs.get('where'))
        kwargs['n_results']=min(kwargs.get('n_results',3),max(1,len(self.ids)))
        return self.collection.query(**kwargs)
    def get(self,**kwargs):
        kwargs['where']=self.where(kwargs.get('where'))
        return self.collection.get(**kwargs)
    def count(self):return len(self.ids)


def scoped_store(store,allowed_ids):
    views={name:ReadOnlyPool(col,set(allowed_ids)) if name in {'dish_text','dish_image'} else col
           for name,col in store.collections.items()}
    return VectorStore(store.path,store.client,store.text_embedder,store.image_embedder,views)


def local_runtime(store):
    def forbidden(*args,**kwargs):raise AssertionError('No conversational/paid agent may run in this evaluation.')
    workflow=RecommendationWorkflow(preference_extractor=lambda q:resolve_dish_preferences(q,UserPreferences()),
        retrieve=lambda q,p,**kwargs:retrieve_candidates(store,q,p,candidate_depth=20,retrieval_k=3,**kwargs),
        profile_agent=forbidden,trend_agent=forbidden,style_agent=forbidden,nutrition_agent=forbidden,recommender=forbidden)
    return CompiledGraphWorkflow(build_recommendation_graph(workflow),retrieval_only=True)


def score_rows(candidates,qrels):
    by_concept={j['concept_id']:j for j in qrels}
    returned=[]
    for candidate in candidates:
        cid=candidate['record']['concept_id'];judgment=by_concept[cid]
        aligned=candidate['id']==judgment['candidate_id']
        returned.append(dict(id=candidate['id'],concept_id=cid,name=candidate['record'].get('name_vi') or candidate['record'].get('name'),
            label=judgment['label'] if aligned else None,
            judgment_status='FROZEN_VARIANT' if aligned else 'UNJUDGED_VARIANT',
            expected_representative_id=judgment['candidate_id'],reason=judgment['reason'] if aligned else
            'Returned variant is not the frozen representative; no label transfer or post-ranking relabel.',candidate=candidate))
    return returned


def metrics_for(status,returned,qrels):
    if status=='needs_clarification':return None,'NEEDS_CONFIRMATION_NOT_A_COMPLETED_RANKING'
    if any(r['label'] is None for r in returned):return None,'UNJUDGED_RETURNED_VARIANT'
    labels={j['concept_id']:j['label'] for j in qrels}
    if 'U' in labels.values():return None,'U_IN_FROZEN_QRELS'
    if not any(v in {1,2} for v in labels.values()):return None,'NO_POSITIVE_QREL_EVALUATE_ABSTENTION_SEPARATELY'
    return ranking_metrics([r['concept_id'] for r in returned],labels),'COMPLETE_FROZEN_QRELS'
