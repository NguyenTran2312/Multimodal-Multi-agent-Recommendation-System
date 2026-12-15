"""PF48 evaluation adapters and post-retrieval analysis, never production policy."""
from __future__ import annotations

from collections import defaultdict

from evaluation.heldout30.benchmark import (
    sha256, verify_hashes, write_json, freeze_bundle, primary_rank, metrics, paired_bootstrap,
)


class CollectionView:
    """Read-only wrapper; full scope never adds an ID predicate to legacy metadata."""
    def __init__(self, collection, ids=None):
        self.collection = collection
        rows = collection.get(**({'ids': list(ids)} if ids is not None else {}), include=['metadatas'])
        self.ids = list(ids) if ids is not None else sorted(rows['ids'])
        self.restricted = ids is not None
        if len(self.ids) != len(set(self.ids)) or set(rows['ids']) != set(self.ids):
            raise ValueError('Missing or duplicate scoped IDs')
        if self.restricted and any(m.get('id') != i for i,m in zip(rows['ids'],rows['metadatas'])):
            raise ValueError('Primary dish metadata IDs must match the frozen representatives')

    def count(self):
        return len(self.ids)

    def _kwargs(self, kwargs):
        kwargs = dict(kwargs)
        if self.restricted:
            own = {'id': {'$in': self.ids}}
            kwargs['where'] = {'$and': [own, kwargs['where']]} if kwargs.get('where') else own
        return kwargs

    def get(self, **kwargs):
        return self.collection.get(**self._kwargs(kwargs))

    def query(self, **kwargs):
        kwargs = self._kwargs(kwargs)
        kwargs['n_results'] = min(kwargs.get('n_results',3), self.count())
        result = self.collection.query(**kwargs)
        for n, ids in enumerate(result['ids']):
            order = sorted(range(len(ids)), key=lambda j:(result['distances'][n][j], self.ids.index(ids[j])))
            for key in ('ids','distances','metadatas','documents','embeddings','uris'):
                if result.get(key) is not None:
                    result[key][n] = [result[key][n][j] for j in order]
        return result


class ExperimentStore:
    def __init__(self, backend, method, *, ranking_ids=None, control_vectors=None):
        if method not in {'T','M','C'}:
            raise ValueError(method)
        self.backend, self.method = backend, method
        self.text_embedder, self.image_embedder = backend.text_embedder, backend.image_embedder
        self.control_vectors = control_vectors
        self.scope = 'ranking14' if ranking_ids is not None else 'full_production'
        self.collections = {name:CollectionView(col, ranking_ids if ranking_ids is not None else None)
            for name,col in backend.collections.items()
            if ranking_ids is None or name in {'dish_text','dish_image'}}
        self.trace = []

    def has_collection(self,name):
        return name in self.collections

    def search(self, kind, query, preferences, *, k=5, modality='text', strict_only=False, query_image=None):
        from src.retrieval.vector_store import VectorStore
        from src.retrieval.search import build_where
        if query_image is not None:
            raise ValueError('Approved PF48 inputs contain no image attachments')
        if modality not in {'text','image'} or k <= 0:
            raise ValueError('Invalid modality or depth')
        prefix = {'dishes':'dish','reviews':'review'}.get(kind,kind)
        name = f'{prefix}_{modality}'
        if name not in self.collections:
            raise ValueError(f'Unexpected missing collection {name}; never score as empty abstention')
        collection = self.collections[name]
        call = {'kind':kind,'modality':modality,'collection':name,'scope':self.scope,
                'collection_count':collection.count(),'requested_k':k,'strict_only':strict_only}
        self.trace.append(call)
        if self.method == 'T' and modality == 'image':
            call.update(path='image_disabled_for_T',returned_ids=[])
            return []
        if collection.count() == 0:
            call.update(path='genuinely_empty_production_collection',returned_ids=[])
            return []
        if self.method == 'C' and name == 'dish_image':
            import numpy as np
            vector = np.asarray(self.image_embedder.embed_text(query),dtype=np.float32)
            rows = collection.get(where=build_where(preferences,strict_only=strict_only),
                                  include=['metadatas','documents'])
            found = []
            for item_id,metadata,document in zip(rows['ids'],rows['metadatas'],rows['documents']):
                if self.control_vectors is None or item_id not in self.control_vectors:
                    raise ValueError('Caption control missing an actual image-channel ID')
                delta = np.asarray(self.control_vectors[item_id],dtype=np.float32)-vector
                found.append({'id':item_id,'record':metadata,'document':document,
                              'distance':float(np.dot(delta,delta)),'modality':'image'})
            result = sorted(found,key=lambda x:(x['distance'],collection.ids.index(x['id'])))[:k]
            call['path'] = 'clip_text_to_memory_clip_text'
        else:
            result = VectorStore.search(self,kind,query,preferences,k=min(k,collection.count()),
                                         modality=modality,strict_only=strict_only)
            call['path'] = 'stored_vectors'
        call['returned_ids'] = [r['id'] for r in result]
        return result


def policy_checks(row,label):
    """Mechanical checks only; semantic content is separately adjudicated after the run."""
    expected = label['expected_decision']
    candidates = row.get('candidates',[])
    actual = row['status']
    status_match = actual == expected
    presence_match = not candidates if label['zero_candidates_required'] else bool(candidates)
    message_present = bool(row.get('formatted_response','').strip())
    blocked = actual in {'needs_clarification','insufficient_evidence','no_match'}
    targets = label.get('acceptable_target_concepts')
    return {'status_match':status_match,'candidate_presence_match':presence_match,
        'message_present':message_present,'structural_pass':status_match and presence_match and message_present,
        'false_block':expected == 'retrieval_only' and (blocked or (actual=='retrieval_only' and not candidates)),
        'target_found':any(c.get('record',{}).get('concept_id') in targets for c in candidates) if targets else None,
        'system_error':actual=='error','content_review_required':True}


def rank_summary(observations,cases,judgments,*,seed=20261215):
    by_case = {c['id']:c for c in cases if c['slice']=='ranking'}
    qrels = defaultdict(dict)
    expected_ids = {}
    for j in judgments:
        qrels[j['case_id']][j['concept_id']] = j['proposed_label']
        expected_ids[j['case_id'],j['concept_id']] = j['candidate_id']
    scores, outcomes = defaultdict(dict), []
    for row in observations:
        if row['phase']!='warm' or row['repeat']!=0 or row['case_id'] not in by_case:
            continue
        cid = row['case_id'];returned = row['candidates']
        ids = [r['record']['concept_id'] for r in returned]
        if any(r['id'] != expected_ids[cid,r['record']['concept_id']] for r in returned):
            raise ValueError('No relevance transfer to a different variant')
        score = metrics(ids,qrels[cid])
        if score is not None:
            scores[row['method']][cid] = score
        outcomes.append({'case_id':cid,'method':row['method'],'status':row['status'],
            'returned':[{'id':r['id'],'concept_id':r['record']['concept_id'],
                         'label':qrels[cid][r['record']['concept_id']]} for r in returned],
            'metrics':score,'duplicate_concepts':len(ids)-len(set(ids))})
    complete = sorted(scores['T'])
    if not complete or any(sorted(scores[m])!=complete for m in ('M','C')):
        raise ValueError('Invalid or differing complete-qrel denominators')
    def means(method,ids):
        return {k:sum(scores[method][i][k] for i in ids)/len(ids) for k in scores[method][ids[0]]}
    contrasts = {}
    for left,right in [('M','T'),('C','T'),('M','C')]:
        value = paired_bootstrap([{'group':by_case[i]['intent_group'],
            'delta':scores[left][i]['ndcg3']-scores[right][i]['ndcg3']} for i in complete],
            draws=10000,seed=seed)
        value['planned_gain_threshold_met'] = value['mean_delta']>=.05 and value['ci95'][0]>0
        contrasts[left+'-'+right] = value
    slices = {field:{v:{m:means(m,[i for i in complete if by_case[i][field]==v]) for m in ('T','M','C')}
                     for v in sorted({by_case[i][field] for i in complete})}
              for field in ('language','intent_group')}
    return {'complete_case_ids':complete,'official_case_count':len(complete),
        'aggregate':{m:means(m,complete) for m in ('T','M','C')},
        'paired_ndcg3':contrasts,'by_slice':slices,'cases':outcomes}
