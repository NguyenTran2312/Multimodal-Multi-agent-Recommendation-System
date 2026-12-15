"""Offline paired T/M/C experiment. Parent copies index; child exits before Windows cleanup."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evaluation.heldout30.benchmark import MethodStore, primary_rank, sha256, summarize, verify_hashes, write_json


def check_frozen():
    frozen = ROOT / 'evaluation/heldout30/frozen_v1'
    manifest = json.loads((frozen / 'FREEZE_MANIFEST.json').read_text(encoding='utf-8'))
    assert manifest['execution_authorized'] and manifest['status'] == 'APPROVED_FROZEN_EXECUTION_AUTHORIZED'
    verify_hashes(frozen, manifest['files_sha256'])
    verify_hashes(ROOT, manifest['original_inputs_sha256'])
    verify_hashes(ROOT, manifest['runner_sha256'])
    verify_hashes(ROOT, manifest['model_files_sha256'])
    current = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze', '--all'], text=True).splitlines()
    assert current == manifest['pip_freeze'], 'Environment changed after freeze'
    return frozen, manifest


def clean(value):
    if hasattr(value, 'model_dump'):
        return clean(value.model_dump())
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    return value


def child(index_path, output):
    import numpy as np
    from src.embeddings.text import TextEmbedder
    from src.embeddings.image import ImageEmbedder
    from src.retrieval.vector_store import VectorStore
    from src.data.vietnamese import build_clip_text
    from evaluation.dev10.frozen_evaluation import local_runtime
    from src.retrieval.search import build_where

    frozen, manifest = check_frozen()
    config = manifest['run_config']
    cases = json.loads((frozen / 'cases.json').read_text(encoding='utf-8'))['cases']
    by_case = {c['id']: c for c in cases}
    ids = config['candidate_ids']
    models = manifest['model_specs']
    setup = {}
    started = time.perf_counter()
    text = TextEmbedder(models[0]['path'])
    _ = text.model
    setup['minilm_load_seconds'] = time.perf_counter() - started
    print('MiniLM loaded', flush=True)
    started = time.perf_counter()
    image = ImageEmbedder(models[1]['path'])
    _ = image.backend
    setup['clip_load_seconds'] = time.perf_counter() - started
    print('CLIP loaded', flush=True)
    started = time.perf_counter()
    store = VectorStore.open(index_path, text_embedder=text, image_embedder=image)
    setup['copied_index_open_seconds'] = time.perf_counter() - started
    records = {r['id']: r for r in [json.loads(line) for line in
               (ROOT / 'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]}
    reps = {}
    for name, dimension in [('dish_text', 384), ('dish_image', 512)]:
        collection = store.collections[name]
        rows = collection.get(ids=ids, include=['metadatas', 'documents', 'embeddings'])
        raw_config = collection.configuration
        config_collection = {k: v for k, v in raw_config.items() if k != 'embedding_function'}
        config_collection['embedding_function'] = {
            'class': type(raw_config.get('embedding_function')).__name__,
            'used': False, 'reason': 'Explicit frozen-model query_embeddings supplied on every query'}
        assert config_collection['hnsw']['space'] == 'l2', config_collection
        ordered = {i: {'metadata': m, 'document': d, 'vector': list(map(float, v))}
                   for i, m, d, v in zip(rows['ids'], rows['metadatas'], rows['documents'], rows['embeddings'])}
        assert set(ordered) == set(ids)
        assert all(len(x['vector']) == dimension for x in ordered.values())
        for i in ids:
            expected_text = build_clip_text(records[i]) if name == 'dish_image' else None
            if expected_text is not None:
                assert ordered[i]['document'] == expected_text, 'Stored CLIP text differs from frozen raw record'
        reps[name] = {'dimension': dimension, 'distance': 'squared_l2',
                      'collection_configuration': config_collection, 'rows': {i: ordered[i] for i in ids}}
    assert all(reps['dish_text']['rows'][i]['metadata'] == reps['dish_image']['rows'][i]['metadata'] for i in ids)
    started = time.perf_counter()
    control_texts = {i: build_clip_text(records[i]) for i in ids}
    controls = {i: image.embed_text(control_texts[i]) for i in ids}
    setup['clip_control_corpus_encoding_seconds'] = time.perf_counter() - started
    reps['control'] = {'dimension': 512, 'distance': 'squared_l2_exact_float32',
                       'rows': {i: {'document': control_texts[i], 'vector': controls[i]} for i in ids}}
    # Verify an unfiltered exhaustive Chroma distance agrees with exact L2 (backend calibration, not heldout).
    calibration = {}
    for name in ('dish_text', 'dish_image'):
        query = reps[name]['rows'][ids[0]]['vector']
        actual = store.collections[name].query(query_embeddings=[query], n_results=14,
                    where={'id': {'$in': ids}}, include=['distances'])
        errors = []
        for i, distance in zip(actual['ids'][0], actual['distances'][0]):
            delta = np.array(reps[name]['rows'][i]['vector'], dtype=np.float32) - np.array(query, dtype=np.float32)
            errors.append(abs(float(np.dot(delta, delta)) - distance))
        assert len(actual['ids'][0]) == 14 and max(errors) < 1e-5
        calibration[name] = {'max_absolute_l2_error': max(errors), 'count': len(errors)}
    write_json(output / 'representations.json', reps)
    write_json(output / 'setup.json', {'seconds': setup, 'backend_calibration': calibration,
        'representations_sha256': sha256(output / 'representations.json'),
        'model_specs': models, 'freeze_manifest_sha256': sha256(frozen / 'FREEZE_MANIFEST.json'),
        'torch_threads': __import__('torch').get_num_threads(), 'cpu': __import__('platform').processor(),
        'cpu_only': not __import__('torch').cuda.is_available(),
        'environment': {k: os.environ.get(k) for k in ['HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'ANONYMIZED_TELEMETRY']}})
    methods = {m: MethodStore(store, m, ids, controls) for m in ('T', 'M', 'C')}
    workflows = {m: local_runtime(view) for m, view in methods.items()}
    observations = []
    journal = output / 'observations.jsonl'
    with journal.open('x', encoding='utf-8') as stream:
        for n, entry in enumerate(config['schedule']):
            case, view = by_case[entry['case_id']], methods[entry['method']]
            view.unsupported_kinds.clear()
            view.channel_calls.clear()
            started = time.perf_counter()
            if case['slice'] == 'ranking':
                result = {'status': 'primary_raw_ranking', 'preferences': {},
                          'candidates': primary_rank(view, case['query'])}
            else:
                result = workflows[entry['method']].recommend(case['query'])
            elapsed = time.perf_counter() - started
            row = clean({**entry, 'sequence': n, 'seconds': elapsed, 'status': result['status'],
                         'query': case['query'], 'preferences': result.get('preferences', {}),
                         'candidates': result.get('candidates', []),
                         'clarification': result.get('clarification'),
                         'image_diagnostics': result.get('image_diagnostics'),
                         'unsupported_kinds': list(view.unsupported_kinds),
                         'channel_calls': list(view.channel_calls)})
            assert all(c['id'] in ids for c in row['candidates'])
            observations.append(row)
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')
            stream.flush()
            if (n + 1) % 30 == 0:
                print(f'{n + 1}/{len(config["schedule"])} retrieval calls complete', flush=True)
    # Labels are loaded after the entire output journal is closed.
    judgments = json.loads((frozen / 'qrels_proposed.json').read_text(encoding='utf-8'))['judgments']
    summary = summarize(observations, cases, judgments)
    assert summary['complete_case_ids'] == config['official_complete_case_ids']
    from collections import defaultdict
    repeat_outputs = defaultdict(list)
    for row in observations:
        repeat_outputs[(row['case_id'], row['method'])].append((row['status'], [c['id'] for c in row['candidates']]))
    deterministic = all(all(v == values[0] for v in values) for values in repeat_outputs.values())
    summary['repeat_rankings_and_status_identical'] = deterministic
    assert deterministic, 'Ranking varies across repeats: retain outputs and investigate before interpretation'
    summary['latency'] = {}
    for m in methods:
        summary['latency'][m] = {}
        for phase in ('first_pass', 'warm'):
            for track in ('ranking', 'robustness'):
                values = [r['seconds'] for r in observations if r['method'] == m and r['phase'] == phase
                          and (by_case[r['case_id']]['slice'] == 'ranking') == (track == 'ranking')]
                summary['latency'][m][phase + '_' + track] = {'count': len(values),
                    'median_ms': float(np.median(values) * 1000), 'mean_ms': float(np.mean(values) * 1000),
                    'min_ms': min(values) * 1000, 'max_ms': max(values) * 1000}
    summary['generation_assertions'] = 'NOT_ASSESSED: no conversational agents or generated answers'
    write_json(output / 'results.json', summary)
    print(json.dumps({'aggregate': summary['aggregate'], 'contrasts': summary['paired_ndcg3'],
                      'repeat_rankings_and_status_identical': deterministic}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--child-index')
    parser.add_argument('--output', default='evaluation/heldout30/run_v1')
    args = parser.parse_args()
    output = ROOT / args.output
    if args.child_index:
        child(args.child_index, output)
        return
    check_frozen()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'ATTEMPT.json', {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'client_date': '2026-12-15', 'status': 'STARTED', 'command': sys.argv,
        'freeze_manifest_sha256': sha256(ROOT / 'evaluation/heldout30/frozen_v1/FREEZE_MANIFEST.json')})
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', ANONYMIZED_TELEMETRY='False',
               HF_HUB_DISABLE_TELEMETRY='1', HF_HUB_DISABLE_IMPLICIT_TOKEN='1', HF_HUB_DISABLE_XET='1',
               GRADIO_ANALYTICS_ENABLED='False', PYTHONDONTWRITEBYTECODE='1', TOKENIZERS_PARALLELISM='false',
               LANGCHAIN_TRACING_V2='false', LANGSMITH_TRACING='false')
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='heldout30_') as tmp:
        index = Path(tmp) / 'chroma'
        shutil.copytree(ROOT / 'data/chroma', index)
        with (output / 'execution.log').open('x', encoding='utf-8') as log:
            process = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()),
                        '--child-index', str(index), '--output', str(output)], cwd=ROOT, env=env,
                        stdout=log, stderr=subprocess.STDOUT)
    frozen, manifest = check_frozen()
    write_json(output / 'COMPLETION.json', {'exit_code': process.returncode,
        'elapsed_parent_seconds': time.perf_counter() - started, 'temporary_index_removed': True,
        'original_inputs_verified': len(manifest['original_inputs_sha256']),
        'completed_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'artifacts_sha256': {p.name: sha256(p) for p in output.iterdir() if p.is_file()}})
    print(json.dumps({'exit_code': process.returncode, 'output': str(output)}))
    if process.returncode:
        raise SystemExit(process.returncode)


if __name__ == '__main__':
    main()
