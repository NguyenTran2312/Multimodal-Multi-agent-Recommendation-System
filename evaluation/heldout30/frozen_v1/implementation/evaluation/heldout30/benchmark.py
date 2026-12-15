"""Held-out evaluation mechanics. No query-specific rules or labels in retrieval."""
from __future__ import annotations

import hashlib
import json
import math
import random
import shutil
from collections import defaultdict
from pathlib import Path


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def verify_hashes(root, hashes):
    bad = [name for name, expected in hashes.items()
           if not (Path(root) / name).is_file() or sha256(Path(root) / name) != expected]
    if bad:
        raise ValueError(f'Input checksum mismatch: {bad}')


def freeze_bundle(proposal, destination, authority):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    shutil.copytree(proposal, destination)
    manifest = {**authority, 'files_sha256': {
        p.relative_to(destination).as_posix(): sha256(p)
        for p in destination.rglob('*') if p.is_file()}}
    write_json(destination / 'FREEZE_MANIFEST.json', manifest)
    return manifest


class PoolView:
    """Non-mutating pre-search ID constraint plus a deterministic exact-distance tie order."""
    def __init__(self, collection, ids):
        self.collection = collection
        self.ids = list(ids)
        rows = collection.get(ids=self.ids, include=['metadatas'])
        if set(rows['ids']) != set(self.ids) or len(rows['ids']) != len(self.ids):
            raise ValueError('Candidate pool missing or duplicate IDs')
        if any(m.get('id') != i for i, m in zip(rows['ids'], rows['metadatas'])):
            raise ValueError('Metadata ID mismatch')

    def where(self, existing):
        own = {'id': {'$in': self.ids}}
        return {'$and': [own, existing]} if existing else own

    def query(self, **kwargs):
        kwargs['where'] = self.where(kwargs.get('where'))
        kwargs['n_results'] = min(kwargs.get('n_results', 3), len(self.ids))
        result = self.collection.query(**kwargs)
        for n, ids in enumerate(result['ids']):
            order = sorted(range(len(ids)), key=lambda j: (result['distances'][n][j], self.ids.index(ids[j])))
            for key in ('ids', 'distances', 'metadatas', 'documents', 'embeddings', 'uris'):
                if result.get(key) is not None:
                    result[key][n] = [result[key][n][j] for j in order]
        return result

    def get(self, **kwargs):
        kwargs['where'] = self.where(kwargs.get('where'))
        return self.collection.get(**kwargs)

    def count(self):
        return len(self.ids)


class MethodStore:
    """Only modality differs. Non-dish routing is logged, never forced to dish by an oracle."""
    def __init__(self, backend, method, ids, control_vectors=None):
        if method not in {'T', 'M', 'C'}:
            raise ValueError(method)
        self.backend, self.method, self.ids = backend, method, list(ids)
        self.control_vectors = control_vectors
        self.collections = {key: PoolView(backend.collections[key], self.ids)
                            for key in ('dish_text', 'dish_image')}
        self.text_embedder, self.image_embedder = backend.text_embedder, backend.image_embedder
        self.unsupported_kinds = []
        self.channel_calls = []

    def has_collection(self, name):
        return name in self.collections

    def search(self, kind, query, preferences, *, modality='text', k=5, strict_only=False, query_image=None):
        from src.retrieval.vector_store import VectorStore
        from src.retrieval.search import build_where

        if kind not in {'dish', 'dishes'}:
            self.unsupported_kinds.append(kind)
            return []
        if query_image is not None:
            raise ValueError('This approved benchmark has text queries only')
        if modality == 'image' and self.method == 'T':
            return []
        self.channel_calls.append({'kind': kind, 'modality': modality})
        if modality != 'image' or self.method != 'C':
            # Call the unmodified production search against ID-scoped collection views.
            return VectorStore.search(self, kind, query, preferences, k=min(k, len(self.ids)),
                                      modality=modality, strict_only=strict_only)
        import numpy as np
        vector = np.asarray(self.image_embedder.embed_text(query), dtype=np.float32)
        where = build_where(preferences, strict_only=strict_only)
        rows = self.collections['dish_text'].get(where=where, include=['metadatas', 'documents'])
        found = []
        for item_id, metadata, document in zip(rows['ids'], rows['metadatas'], rows['documents']):
            delta = np.asarray(self.control_vectors[item_id], dtype=np.float32) - vector
            found.append({'id': item_id, 'record': metadata, 'document': document,
                          'distance': float(np.dot(delta, delta)), 'modality': 'image'})
        return sorted(found, key=lambda row: (row['distance'], self.ids.index(row['id'])))[:k]


def primary_rank(store, query):
    from src.retrieval.fusion import fuse_rank
    from src.retrieval.ranking import rerank_candidates
    from src.retrieval.external import deduplicate_candidates
    text = store.search('dish', query, {}, k=14, modality='text')
    image = store.search('dish', query, {}, k=14, modality='image')
    return deduplicate_candidates(rerank_candidates(fuse_rank(text, image), {}, query=query))[:3]


def metrics(returned, labels):
    if len(returned) != len(set(returned)) or any(i not in labels for i in returned):
        raise ValueError('Duplicate or unjudged candidate')
    if any(v not in {0, 1, 2} for v in labels.values()):
        return None
    positives = sum(v > 0 for v in labels.values())
    if not positives:
        return None
    top = returned[:3]
    dcg = lambda values: sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(values))
    ideal = dcg(sorted(labels.values(), reverse=True)[:3])
    relevant = sum(labels[i] > 0 for i in top)
    return {'ndcg3': dcg([labels[i] for i in top]) / ideal,
            'precision3': relevant / 3, 'recall3': relevant / positives,
            'mrr3': next((1 / (n + 1) for n, i in enumerate(top) if labels[i] > 0), 0),
            'known_zero_count': sum(labels[i] == 0 for i in top)}


def paired_bootstrap(rows, *, draws=10000, seed=20261214):
    import numpy as np
    groups = defaultdict(list)
    for row in rows:
        groups[row['group']].append(row['delta'])
    values = [sum(group) / len(group) for _, group in sorted(groups.items())]
    rng = random.Random(seed)
    sampled = [sum(rng.choices(values, k=len(values))) / len(values) for _ in range(draws)]
    return {'mean_delta': sum(values) / len(values),
            'ci95': [float(x) for x in np.quantile(sampled, [0.025, 0.975])],
            'clusters': len(values), 'draws': draws, 'seed': seed,
            'estimand': 'equally weighted intent-group mean paired delta'}


def summarize(observations, cases, judgments):
    """Labels enter ONLY here, after all retrieval outputs have been persisted."""
    by_case = {c['id']: c for c in cases}
    labels = defaultdict(dict)
    for judgment in judgments:
        labels[judgment['case_id']][judgment['concept_id']] = judgment['proposed_label']
    selected = [r for r in observations if r['phase'] == 'warm' and r['repeat'] == 0]
    enriched, complete = [], defaultdict(dict)
    for row in selected:
        case = by_case[row['case_id']]
        rels = labels[row['case_id']]
        concepts = [c['record']['concept_id'] for c in row['candidates']]
        judged = [{'id': c['id'], 'concept_id': c['record']['concept_id'],
                   'label': rels[c['record']['concept_id']]} for c in row['candidates']]
        score = metrics(concepts, rels) if case['slice'] == 'ranking' else None
        if score is not None:
            complete[row['method']][row['case_id']] = score
        if case['slice'] == 'ranking':
            outcome = 'COMPLETE_QRELS' if score else 'INCOMPLETE_U_QRELS'
        elif row['status'] == 'needs_clarification':
            outcome = 'CLARIFICATION'
        elif row['unsupported_kinds']:
            outcome = 'UNSUPPORTED_ROUTING_EMPTY' if not concepts else 'UNSUPPORTED_ROUTING_WITH_CANDIDATES'
        elif concepts:
            outcome = 'UNSUPPORTED_RECOMMENDATIONS' if 'U' in rels.values() else 'FALSE_POSITIVE_RECOMMENDATIONS'
        else:
            outcome = 'EMPTY_NO_MATCH_NO_EXPLICIT_UNKNOWN_EXPLANATION'
        enriched.append({**{k: row[k] for k in ('case_id', 'method', 'status', 'preferences', 'unsupported_kinds')},
                         'slice': case['slice'], 'expected_handling': case['expected_handling'],
                         'returned': judged, 'metrics': score, 'outcome': outcome,
                         'returned_unknown': sum(x['label'] == 'U' for x in judged),
                         'known_zero_count': sum(x['label'] == 0 for x in judged),
                         'duplicate_concepts': len(concepts) - len(set(concepts))})
    def means(ids, method):
        rows = [complete[method][i] for i in ids]
        return {key: sum(r[key] for r in rows) / len(rows) for key in rows[0]} if rows else None
    ids = sorted(complete['T'])
    if any(sorted(complete[m]) != ids for m in ('M', 'C')):
        raise ValueError('Different official denominators')
    aggregate = {m: means(ids, m) for m in ('T', 'M', 'C')}
    contrasts = {}
    for left, right in [('M', 'T'), ('C', 'T'), ('M', 'C')]:
        contrast = paired_bootstrap([{'group': by_case[i]['intent_group'],
            'delta': complete[left][i]['ndcg3'] - complete[right][i]['ndcg3']} for i in ids])
        contrast['planned_gain_threshold_met'] = contrast['mean_delta'] >= .05 and contrast['ci95'][0] > 0
        contrasts[f'{left}-{right}'] = contrast
    slices = {}
    for field in ('language', 'intent_group'):
        slices[field] = {value: {m: means([i for i in ids if by_case[i][field] == value], m)
                                for m in ('T', 'M', 'C')}
                         for value in sorted({by_case[i][field] for i in ids})}
    return {'complete_case_ids': ids, 'ranking_case_count': 18, 'official_case_count': len(ids),
            'aggregate': aggregate, 'paired_ndcg3': contrasts, 'by_slice': slices, 'cases': enriched}
