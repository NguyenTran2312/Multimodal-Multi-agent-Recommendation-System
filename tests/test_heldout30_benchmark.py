"""Synthetic fixtures only: held-out queries/labels must never enter regression tests."""
import math

import pytest

from evaluation.heldout30.benchmark import (
    PoolView, MethodStore, metrics, paired_bootstrap, freeze_bundle, verify_hashes, summarize,
)


class Collection:
    def __init__(self):
        self.last = None

    def get(self, **kwargs):
        self.last = kwargs
        return {'ids': ['a', 'b'], 'metadatas': [{'id': 'a'}, {'id': 'b'}], 'documents': ['A', 'B']}

    def query(self, **kwargs):
        self.last = kwargs
        return {'ids': [['b', 'a']], 'metadatas': [[{'id': 'b'}, {'id': 'a'}]],
                'documents': [['B', 'A']], 'distances': [[0.5, 0.5]]}


def test_pool_filters_before_search_preserves_hard_constraints_and_stable_ties():
    col = Collection()
    pool = PoolView(col, ['a', 'b'])
    result = pool.query(n_results=20, where={'price': {'$eq': '$'}})
    assert col.last['n_results'] == 2
    assert col.last['where'] == {'$and': [{'id': {'$in': ['a', 'b']}}, {'price': {'$eq': '$'}}]}
    assert result['ids'] == [['a', 'b']]
    assert result['documents'] == [['A', 'B']]


def test_pool_rejects_missing_or_misaligned_ids():
    with pytest.raises(ValueError):
        PoolView(Collection(), ['a', 'missing'])


class Backend:
    def __init__(self):
        self.collections = {'dish_text': Collection(), 'dish_image': Collection()}
        self.text_embedder = None
        self.image_embedder = None
        self.calls = []

    def search(self, kind, query, preferences, **kwargs):
        self.calls.append((kind, kwargs['modality']))
        return [{'id': 'a', 'distance': 0.1}]


def test_text_baseline_never_calls_image_and_out_of_pool_routing_is_logged():
    backend = Backend()
    store = MethodStore(backend, 'T', ['a', 'b'])
    assert store.search('dish', 'synthetic', {}, modality='image') == []
    assert backend.calls == []
    assert store.search('restaurants', 'synthetic', {}, modality='text') == []
    assert store.unsupported_kinds == ['restaurants']


def test_caption_control_uses_memory_vectors_and_filtered_ids_not_photo_search():
    class Encoder:
        def embed_text(self, query): return [1., 0.]
    backend = Backend()
    backend.image_embedder = Encoder()
    control = {'a': [0., 1.], 'b': [1., 0.]}
    store = MethodStore(backend, 'C', ['a', 'b'], control)
    rows = store.search('dish', 'synthetic', {'price': '$'}, modality='image', k=14)
    assert [r['id'] for r in rows] == ['b', 'a']
    assert rows[0]['distance'] == 0
    assert backend.calls == []
    assert backend.collections['dish_text'].last['where']['$and'][1] == {'price': {'$eq': '$'}}


def test_photo_method_calls_original_image_query_with_same_pool():
    class Encoder:
        calls = []
        def embed_text(self, query):
            self.calls.append(query)
            return [1., 0.]
    backend = Backend()
    backend.image_embedder = Encoder()
    store = MethodStore(backend, 'M', ['a', 'b'])
    rows = store.search('dish', 'toy query', {}, modality='image', k=14)
    assert store.image_embedder.calls == ['toy query']
    assert backend.collections['dish_image'].last['where'] == {'id': {'$in': ['a', 'b']}}
    assert [r['id'] for r in rows] == ['a', 'b']
    assert backend.calls == []  # Production VectorStore.search runs on scoped views.


def test_real_chroma_scope_and_control_keep_identical_strict_filters(tmp_path):
    import chromadb
    from src.retrieval.vector_store import VectorStore
    class Encoder:
        def embed_text(self, query): return [1., 0.]
        def embed_texts(self, queries): return [[1., 0.] for _ in queries]
    client = chromadb.EphemeralClient()
    collections = {}
    # Unique toy collection names avoid cross-test client reuse. No real index/model is opened.
    import uuid
    for channel in ('text', 'image'):
        col = client.create_collection('toy-' + uuid.uuid4().hex)
        col.upsert(ids=['a', 'b', 'outside'], embeddings=[[0., 1.], [1., 0.], [1., 0.]],
                   metadatas=[{'id': 'a', 'price': '$'}, {'id': 'b', 'price': '$$'}, {'id': 'outside', 'price': '$'}],
                   documents=['A', 'B', 'OUTSIDE'])
        collections['dish_' + channel] = col
    backend = VectorStore(tmp_path, client, Encoder(), Encoder(), collections)
    controls = {'a': [0., 1.], 'b': [1., 0.]}
    for method in ('T', 'M', 'C'):
        store = MethodStore(backend, method, ['a', 'b'], controls)
        prefs = {'strict_constraints': {'price': '$'}}
        text_rows = store.search('dish', 'toy', prefs, k=14, modality='text', strict_only=True)
        image_rows = store.search('dish', 'toy', prefs, k=14, modality='image', strict_only=True)
        assert [r['id'] for r in text_rows] == ['a']
        assert [r['id'] for r in image_rows] == ([] if method=='T' else ['a'])
        assert text_rows[0]['distance'] == pytest.approx(2.)
    for col in collections.values():
        client.delete_collection(col.name)


def test_metric_formula_fixed_precision_and_duplicate_rejection():
    qrels = {'a': 2, 'b': 1, 'c': 0, 'd': 0}
    score = metrics(['b', 'c', 'a'], qrels)
    assert score['ndcg3'] == pytest.approx((1 + 3 / 2) / (3 + 1 / math.log2(3)))
    assert score['precision3'] == pytest.approx(2 / 3)
    assert score['recall3'] == 1
    assert score['mrr3'] == 1
    assert metrics(['a'], qrels)['precision3'] == pytest.approx(1 / 3)
    with pytest.raises(ValueError): metrics(['a', 'a'], qrels)
    with pytest.raises(ValueError): metrics(['outside'], qrels)


@pytest.mark.parametrize('unknown', ['U', None])
def test_incomplete_labels_are_not_zero(unknown):
    assert metrics(['a'], {'a': 2, 'b': unknown}) is None


def test_bootstrap_is_paired_by_cluster_and_reproducible():
    rows = [{'group': g, 'delta': d} for g, d in [('x', 0.5), ('x', 0.5), ('y', -0.5), ('y', -0.5)]]
    result = paired_bootstrap(rows, draws=1000, seed=12)
    assert result == paired_bootstrap(rows, draws=1000, seed=12)
    assert result['mean_delta'] == 0
    assert result['clusters'] == 2
    assert result['ci95'] == [-0.5, 0.5]


def test_summary_keeps_unknown_null_and_routing_failures_out_of_complete_means():
    cases = [dict(id='toy-rank', slice='ranking', language='en', intent_group='toy-group', expected_handling='rank'),
             dict(id='toy-u', slice='ranking', language='en', intent_group='unknown-group', expected_handling='rank'),
             dict(id='toy-missing', slice='missing_evidence', expected_handling='abstain'),
             dict(id='toy-ambiguous', slice='clarification', expected_handling='clarify')]
    judgments = [dict(case_id=c['id'], concept_id='toy', proposed_label=label)
                 for c, label in zip(cases, [2, 'U', 'U', None])]
    rows = []
    for method in ['T', 'M', 'C']:
        for case in cases:
            rows.append(dict(phase='warm', repeat=0, method=method, case_id=case['id'],
                             status='no_match' if case['id']=='toy-missing' else 'retrieval_only',
                             preferences={}, unsupported_kinds=['restaurants'] if case['id']=='toy-missing' else [],
                             candidates=[] if case['id']=='toy-missing' else [dict(id='toy-id', record={'concept_id': 'toy'})]))
    result = summarize(rows, cases, judgments)
    assert result['official_case_count'] == 1
    assert result['aggregate']['M']['ndcg3'] == 1
    assert result['paired_ndcg3']['M-T']['clusters'] == 1
    outcomes = {r['case_id']: r for r in result['cases'] if r['method']=='T'}
    assert outcomes['toy-u']['metrics'] is None
    assert outcomes['toy-u']['returned'][0]['label'] == 'U'
    assert outcomes['toy-ambiguous']['returned'][0]['label'] is None
    assert outcomes['toy-missing']['outcome'] == 'UNSUPPORTED_ROUTING_EMPTY'


def test_freeze_preserves_bytes_and_refuses_overwrite_and_tampering(tmp_path):
    proposal = tmp_path / 'proposal'
    proposal.mkdir()
    (proposal / 'cases.json').write_bytes(b'{"status":"draft"}\r\n')
    dest = tmp_path / 'frozen'
    frozen = freeze_bundle(proposal, dest, {'approval': 'approved', 'execution_authorized': True})
    assert (dest / 'cases.json').read_bytes() == (proposal / 'cases.json').read_bytes()
    verify_hashes(dest, frozen['files_sha256'])
    with pytest.raises(FileExistsError): freeze_bundle(proposal, dest, {})
    (dest / 'cases.json').write_bytes(b'tampered')
    with pytest.raises(ValueError): verify_hashes(dest, frozen['files_sha256'])
