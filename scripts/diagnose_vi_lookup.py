"""Capture raw channel ranks and live retrieval results without rebuilding data."""
import json
import os
import time
import hashlib

from pilot_commons import DATA, ROOT, save

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'

from src.retrieval.vector_store import VectorStore
from src.retrieval.fusion import fuse_rank
from src.retrieval.ranking import rerank_candidates
from src.ui.chatbot import retrieve_candidates
from src.agents.schemas import UserPreferences


if __name__ == '__main__':
    if (DATA / 'vi_lookup_before.json').exists():
        raise SystemExit('The captured before snapshot already exists; use compare_vi_lookup.py to preserve the historical baseline.')
    baseline = json.loads((DATA / 'run_results14.json').read_text(encoding='utf-8'))
    store = VectorStore.open('data/chroma')
    failures = [case for case in baseline['name_lookup_cases'] if not case['top1_identity_match']]
    rows = []
    for case in failures:
        text = store.search('dish', case['query'], {}, k=20, modality='text')
        image = store.search('dish', case['query'], {}, k=20, modality='image')
        fused = fuse_rank(text, image)
        ranked = rerank_candidates(fused, {})
        expected = case['expected_concept']
        row = dict(query=case['query'], expected=expected,
                   text=[dict(id=x['id'], concept=x['record']['concept_id'], distance=x['distance']) for x in text],
                   image=[dict(id=x['id'], concept=x['record']['concept_id'], distance=x['distance']) for x in image],
                   fusion=[dict(id=x['id'], concept=x['record']['concept_id'], fusion=x['fusion_score'],
                                channels=x['modality_scores'], ranking=x['ranking_score'], components=x['ranking_components']) for x in ranked])
        rows.append(row)
        print(case['query'], flush=True)
        print('text top:',row['text'][:3],flush=True)
        print('image top:',row['image'][:3],flush=True)
        print('fusion winner and expected:', [x for x in row['fusion'] if x['concept'] in {expected,row['fusion'][0]['concept']}],flush=True)
    live = []
    cases = baseline['name_lookup_cases'] + [baseline['soft_dietary']] + baseline['strict_checks']
    for case in cases:
        started = time.perf_counter()
        result = retrieve_candidates(store, case['query'], UserPreferences.model_validate(case['preferences']), candidate_depth=20)
        live.append(dict(id=case['id'], query=case['query'], expected=case.get('expected_concept'),
                         candidates=result, seconds=time.perf_counter()-started))
    save(DATA / 'vi_lookup_before.json', dict(diagnosis=rows, live_cases=live,
          data_sha256=hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest(),
          ranking_source=(ROOT/'src/retrieval/ranking.py').read_text(encoding='utf-8'),
          chatbot_source_sha256=hashlib.sha256((ROOT/'src/ui/chatbot.py').read_bytes()).hexdigest()))
    print('Saved live before snapshot: 34 cases.',flush=True)
