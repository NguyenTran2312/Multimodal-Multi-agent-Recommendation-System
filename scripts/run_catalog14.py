"""Real local 14-concept integration run. No LLM or paid web API calls."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
import time

from pilot_commons import DATA, ROOT, save

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'


def verify_persistence():
    from src.retrieval.vector_store import VectorStore
    store = VectorStore.open('data/chroma')
    manifest = json.loads((DATA / 'manifest14.json').read_text(encoding='utf-8'))
    expected = {a['id'] for a in manifest['assets']}
    records = [json.loads(line) for line in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    expected_text = {r['id'] for r in records}
    channels = {}
    for name in ['dish_text', 'dish_image']:
        rows = store.collections[name].get(include=['metadatas'])
        assert set(rows['ids']) == (expected_text if name=='dish_text' else expected)
        assert len({m['concept_id'] for m in rows['metadatas']}) == 14
        assert all(m.get('source_url') and ((m.get('license') and m.get('author')) or
                   (m.get('recipe_profile_id') and m.get('source_section') and m.get('source_rights_note'))) for m in rows['metadatas'])
        channels[name] = rows
    result = dict(fresh_process=True, records_per_channel={'dish_text':len(expected_text),'dish_image':len(expected)}, concepts_per_channel=14,
                  provenance_preserved=True, counts={n:c.count() for n,c in store.collections.items()}, channels=channels)
    save(DATA / 'persistence14.json', result)
    print(f'Fresh-process persistence: {len(expected_text)} text records / {len(expected)} images / 14 concepts; provenance preserved.', flush=True)


def run():
    from PIL import Image
    from scripts.build_index import build_index
    from src.config import Settings
    from src.agents.schemas import UserPreferences, StrictConstraints
    from src.retrieval.dietary import dietary_status
    from src.retrieval.fusion import fuse_rank
    from src.retrieval.ranking import rerank_candidates
    from src.ui.chatbot import retrieve_candidates, classify_intent

    manifest = json.loads((DATA / 'manifest14.json').read_text(encoding='utf-8'))
    catalog = json.loads((DATA / 'catalog14.json').read_text(encoding='utf-8'))
    for asset in manifest['assets']:
        assert hashlib.sha256((ROOT / asset['path']).read_bytes()).hexdigest() == asset['sha256']
    assert len({a['concept_id'] for a in manifest['assets']}) == 14
    assert len({a['sha256'] for a in manifest['assets']}) == 16

    print('Starting existing build_index() with cached real models...', flush=True)
    started = time.perf_counter()
    store = build_index(Settings(api_key='unused-local-index-only'))
    build_seconds = time.perf_counter() - started
    counts = {n:c.count() for n,c in store.collections.items()}
    expected_text_count = len([line for line in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()])
    assert counts['dish_text'] == expected_text_count and counts['dish_image'] == 16
    print(f'Index built in {build_seconds:.3f}s: {counts}', flush=True)

    def query(case_id, text, prefs, expected=None):
        start = time.perf_counter()
        rows = retrieve_candidates(store, text, prefs, candidate_depth=20, retrieval_k=3)
        seconds = time.perf_counter() - start
        concepts = [r['record'].get('concept_id') for r in rows]
        assert len(concepts) == len(set(concepts)), (case_id, concepts)
        assert len(rows) <= 3
        result = dict(id=case_id, query=text, intent=classify_intent(text), preferences=prefs.model_dump(),
                      expected_concept=expected, top_concept=concepts[0] if concepts else None,
                      top1_identity_match=(concepts[0] == expected) if expected and concepts else False if expected else None,
                      unique_concepts=True, seconds=seconds, candidates=rows)
        print(f'{case_id}: top={result["top_concept"]}; n={len(rows)}; expected={expected}; {seconds:.3f}s', flush=True)
        return result

    names = []
    for concept in catalog:
        names.append(query('VI-' + concept['concept_id'], 'Món ' + concept['name_vi'], UserPreferences(), concept['concept_id']))
        names.append(query('EN-' + concept['concept_id'], concept['name_en'] + ' dish', UserPreferences(), concept['concept_id']))
    soft = query('SOFT-VEGETARIAN', 'Món chay, ưu tiên vegetarian food', UserPreferences(dietary_preferences=['vegetarian']))
    assert soft['candidates'], 'The existing unknown-filling banh mi should be retained as an explicitly unverified soft fallback.'
    assert all(dietary_status(r['record'], 'vegetarian') is not False for r in soft['candidates'])
    assert all(r['match_type'] == 'relaxed' and r['dietary_unknown'] == ['vegetarian']
               for r in soft['candidates'] if dietary_status(r['record'], 'vegetarian') is None)
    strict = []
    for name, requirements in [('VEGETARIAN', ['vegetarian']), ('VEGAN', ['vegan']),
                                ('MULTIPLE', ['vegetarian', 'gluten-free'])]:
        row = query('STRICT-' + name, 'Món ăn, bắt buộc ' + ' và '.join(requirements),
                    UserPreferences(strict_constraints=StrictConstraints(dietary_preferences=requirements)))
        assert row['candidates'] == [], 'No catalog record has positive evidence for these restrictions.'
        strict.append(row)
    strict.append(query('STRICT-CUISINE', 'Món phở, chỉ ẩm thực Nhật', UserPreferences(strict_constraints=StrictConstraints(cuisine=['Japanese']))))
    strict.append(query('STRICT-LOCATION', 'Món phở, bắt buộc tại Hà Nội', UserPreferences(strict_constraints=StrictConstraints(location='Hà Nội'))))
    assert all(not row['candidates'] for row in strict)

    # Show the real photo-level ranking versus user-facing concept-level ranking.
    comparison = []
    for text in ['Món phở bò', 'Vietnamese banh mi sandwich dish']:
        raw = rerank_candidates(fuse_rank(store.search('dish', text, {}, k=20, modality='text'),
                                          store.search('dish', text, {}, k=20, modality='image')), {}, query=text)
        fixed = retrieve_candidates(store, text, UserPreferences(), candidate_depth=20)
        comparison.append(dict(query=text,
                               before_concept_dedup=[dict(id=r['id'], concept=r['record']['concept_id']) for r in raw[:3]],
                               after_concept_dedup=[dict(id=r['id'], concept=r['record']['concept_id']) for r in fixed]))

    images = []
    for asset in manifest['assets']:
        with Image.open(ROOT / asset['path']) as image:
            images.append(image.convert('RGB').copy())
    vectors = store.image_embedder.embed_images(images)
    hits = store.collections['dish_image'].query(query_embeddings=vectors, n_results=1, include=['distances'])
    image_checks = [dict(id=a['id'], retrieved=hits['ids'][i][0], distance=hits['distances'][i][0],
                        passed=a['id'] == hits['ids'][i][0]) for i,a in enumerate(manifest['assets'])]
    assert all(row['passed'] for row in image_checks)
    summaries = {language:dict(top1=sum(r['top1_identity_match'] for r in names if r['id'].startswith(language)), total=14)
                 for language in ['VI-', 'EN-']}
    metadata = store.collections['dish_text'].get(include=['metadatas'])['metadatas']
    source_files = ['src/retrieval/dietary.py', 'src/retrieval/vector_store.py', 'src/retrieval/ranking.py',
                    'src/retrieval/search.py', 'src/retrieval/external.py', 'src/ui/chatbot.py']
    result = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), paid_api_calls=0,
                  source_sha256={p:hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in source_files},
                  llm_generation_run=False, preferences='Manual structured fixtures; no LLM preference extraction',
                  build_seconds=build_seconds, counts=counts,
                  dimensions={n:len(store.collections[n].get(limit=1, include=['embeddings'])['embeddings'][0])
                              for n in ['dish_text','dish_image']},
                  devices=dict(text=str(store.text_embedder.model.device),
                               image=str(next(store.image_embedder.backend.model.parameters()).device)),
                  data=dict(records=expected_text_count, photos=16, concepts=14, image_bytes=sum(a['bytes'] for a in manifest['assets']),
                            vegetarian_false=sum(m.get('vegetarian') is False for m in metadata),
                            vegetarian_unknown=sum('vegetarian' not in m for m in metadata),
                            vegetarian_true=sum(m.get('vegetarian') is True for m in metadata)),
                  name_lookup_summary=summaries, name_lookup_cases=names,
                  soft_dietary=soft, strict_checks=strict, duplicate_comparisons=comparison,
                  image_self_retrieval=image_checks,
                  checks=dict(unique_concept_results=all(r['unique_concepts'] for r in names + [soft] + strict),
                              known_dietary_conflicts_excluded=True, unknown_never_exact=True,
                              strict_unknown_excluded=True, image_self_retrieval_passed=len(image_checks)),
                  limitations=['Name lookups are integration diagnostics, not held-out relevance evaluation.',
                               'Image self-retrieval reuses indexed images, not generalization accuracy.',
                               'There is no positively verified vegetarian item in this 14-concept sample.',
                               'Unknown fillings are a soft fallback with an unverified warning, never a strict vegetarian match.',
                               'Original demo restaurant/recipe data have separate, unverified provenance.',
                               'The OpenAI conversational runtime was not invoked.'])
    save(DATA / 'run_results14.json', result)
    print(json.dumps({k:result[k] for k in ['build_seconds','name_lookup_summary','checks','data']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-persistence', action='store_true')
    args = parser.parse_args()
    os.chdir(ROOT)
    verify_persistence() if args.verify_persistence else run()
