"""Compare the exact captured before cases against current local retrieval."""
import hashlib
import json
import os
import time
import unicodedata
from unittest.mock import patch

from pilot_commons import DATA, ROOT, save

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'

from src.agents.schemas import UserPreferences, StrictConstraints
from src.retrieval.ranking import rerank_candidates
from src.retrieval.vector_store import VectorStore
from src.ui.chatbot import retrieve_candidates


def retrieve(store, query, preferences):
    started = time.perf_counter()
    rows = retrieve_candidates(store, query, preferences, candidate_depth=20)
    concepts = [r['record'].get('concept_id') for r in rows]
    assert len(concepts) == len(set(concepts))
    return dict(candidates=rows, seconds=time.perf_counter()-started)


if __name__ == '__main__':
    before = json.loads((DATA/'vi_lookup_before.json').read_text(encoding='utf-8'))
    previous = json.loads((DATA/'run_results14.json').read_text(encoding='utf-8'))
    fixtures = {row['id']:row for row in previous['name_lookup_cases'] + [previous['soft_dietary']] + previous['strict_checks']}
    assert hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest() == before['data_sha256']
    store = VectorStore.open('data/chroma')
    cases = []
    for case in before['live_cases']:
        assert fixtures[case['id']]['query'] == case['query']
        prefs = UserPreferences.model_validate(fixtures[case['id']]['preferences'])
        result = retrieve(store, case['query'], prefs)
        old = case['candidates'][0]['record']['concept_id'] if case['candidates'] else None
        new = result['candidates'][0]['record']['concept_id'] if result['candidates'] else None
        row = dict(id=case['id'], query=case['query'], expected=case['expected'],
                   before_top1=old, after_top1=new, before_seconds=case['seconds'],
                   after_seconds=result['seconds'], after_candidates=result['candidates'])
        cases.append(row)
        print(f"{row['id']}: {old} -> {new}", flush=True)
    summaries = {}
    for language in ['VI-', 'EN-']:
        rows = [r for r in cases if r['id'].startswith(language)]
        summaries[language] = dict(before=sum(r['before_top1']==r['expected'] for r in rows),
                                   after=sum(r['after_top1']==r['expected'] for r in rows), total=len(rows))
    assert summaries['VI-']['after'] == summaries['EN-']['after'] == 14
    # Additional real-input checks beyond the original four cases.
    variants = []
    for text, expected in [('  MÓN   BÚN   CHẢ!!! ', 'bun_cha'), ('Món bun thit nuong', 'bun_thit_nuong'),
                           (unicodedata.normalize('NFD', 'Món Gỏi cuốn tôm thịt'), 'goi_cuon_tom_thit')]:
        result = retrieve(store, text, UserPreferences())
        assert result['candidates'][0]['record']['concept_id'] == expected
        variants.append(dict(query=text, expected=expected, **result))
    controls = []
    for text in ['Món tương tự bún chả', 'Không ăn bún chả', 'Món Gỏi cuốn tôm', 'Món bún chả hay cơm tấm?']:
        current = retrieve(store, text, UserPreferences())
        assert not any(r['name_match'] for r in current['candidates'])
        def without_name_signal(rows, preferences, **kwargs):
            kwargs.pop('query', None)
            return rerank_candidates(rows, preferences, **kwargs)
        with patch('src.ui.chatbot.rerank_candidates', without_name_signal):
            reference = retrieve(store, text, UserPreferences())
        assert [(r['id'], r['ranking_score']) for r in current['candidates']] == [(r['id'], r['ranking_score']) for r in reference['candidates']]
        controls.append(dict(query=text, unchanged_without_name_signal=True, **current))
    hard = retrieve(store, 'Món Bún chả', UserPreferences(strict_constraints=StrictConstraints(dietary_preferences=['vegetarian'])))
    assert hard['candidates'] == []
    for row in cases:
        if row['id'].startswith('STRICT-'):
            assert row['after_candidates'] == []
        if row['id']=='SOFT-VEGETARIAN':
            assert all(r['record'].get('vegetarian') is not False and r['match_type']=='relaxed' and
                       r['dietary_unknown']==['vegetarian'] for r in row['after_candidates'])
    files=['src/retrieval/ranking.py','src/ui/chatbot.py']
    result = dict(summary=summaries, cases=cases, additional_variants=variants,
                  unchanged_nonlookup_controls=controls, strict_named_lookup=hard,
                  paid_api_calls=0, llm_generation_run=False, index_rebuilt=False,
                  data_sha256=before['data_sha256'], counts={n:c.count() for n,c in store.collections.items()},
                  source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
                  scope='Paired catalog name-lookup diagnostics, not held-out relevance evaluation. Preferences are manual structured fixtures.')
    save(DATA/'vi_lookup_comparison.json', result)
    print(json.dumps(dict(summary=summaries, unchanged_data=True, paid_api_calls=0,
                         control_queries=len(controls), variants=len(variants))), flush=True)
