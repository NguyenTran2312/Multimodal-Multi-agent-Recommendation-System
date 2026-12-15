"""Re-run the unchanged five text cases with recipe-version evidence and fixes."""
from __future__ import annotations

from collections import Counter
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import time

from pilot_commons import ROOT, save

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

from evaluation.dev10.evaluate import grade, ranking_metrics, SOUPS, UNRESOLVED_LIQUID_ROLE, ROLLS
from src.agents.schemas import UserPreferences
from src.retrieval.dish_constraints import resolve_dish_preferences
from src.ui.chatbot import retrieve_candidates

OUT=ROOT/'evaluation/dev10/repair'


def facts(record):
    cid=record['concept_id']
    temperature=record.get('serving_temperature')
    return dict(noodle_soup=record.get('is_soup'), roll=record.get('dish_form')=='roll',
                served_hot=temperature=='hot' if temperature is not None else None,
                served_cold_or_room=temperature in {'cold','room_temperature'} if temperature is not None else None,
                light_meal_fit=record.get('light_meal_fit'), delicate_flavor=record.get('delicate_flavor'),
                low_spice_confirmed=record.get('low_spice_confirmed'), sushi_nigiri=False,
                representative_id=record['id'], source_url=record.get('source_url'),
                source_section=record.get('source_section'), evidence_scope=record.get('evidence_scope'))


def run(reuse_index=False):
    from scripts.build_index import build_index
    from src.config import Settings
    from src.retrieval.vector_store import VectorStore
    os.chdir(ROOT)
    OUT.mkdir(parents=True,exist_ok=True)
    before_path=OUT/'before_results.json'
    if not before_path.exists():
        shutil.copyfile(ROOT/'evaluation/dev10/results.json',before_path)
    before=json.loads(before_path.read_text(encoding='utf-8'))
    cases=[c for c in json.loads((ROOT/'evaluation/dev10/cases.json').read_text(encoding='utf-8')) if c['input_type']=='text']
    records=[json.loads(line) for line in (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len(records)==19 and len({r['concept_id'] for r in records})==14
    by_id={r['id']:r for r in records}
    assert all(by_id[p]['evidence_scope']=='recipe_version' for p in ['recipe_profile_01','recipe_profile_03','recipe_profile_10'])
    assert all(r.get('serving_temperature') is None for r in records if r['source_dataset']=='Wikimedia Commons')
    reps={}
    for record in records:
        cid=record['concept_id']
        if cid not in reps or record.get('recipe_profile_id'):
            reps[cid]=record
    evidence={cid:facts(record) for cid,record in reps.items()}
    judgments={c['id']:{cid:grade(c,f)[0] for cid,f in evidence.items()} for c in cases}
    save(OUT/'representative_evidence.json',evidence)
    save(OUT/'judgments.json',dict(annotator='assistant dev judgments; not independent human ground truth',
         frozen_before_ranking=True, candidate_unit='One designated representative per concept; recipe profiles for pho_bo/bun_bo_hue/goi_cuon_tom_thit. Returned variants are graded from their OWN metadata.',
         recipe_profiles=['recipe_profile_01','recipe_profile_03','recipe_profile_10'],labels=judgments))
    if reuse_index:
        print('Reusing the updated local index; checking records and recipe assertions...',flush=True)
        store=VectorStore.open('data/chroma')
        stored=store.collections['dish_text'].get(include=['metadatas'])
        assert set(stored['ids'])==set(by_id)
        for item_id,meta in zip(stored['ids'],stored['metadatas']):
            for key in ('dish_form','is_soup','serving_temperature','recipe_profile_id','light_meal_fit'):
                assert meta.get(key)==by_id[item_id].get(key)
        previous=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
        assert previous['data_sha256']==hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest()
        build_seconds=None
        index_update_seconds=previous.get('index_update_seconds') or previous['build_seconds']
    else:
        print('Updating existing index with 19 dish records; model weights cached...',flush=True)
        t=time.perf_counter(); store=build_index(Settings(api_key='unused-index-only')); build_seconds=time.perf_counter()-t
        index_update_seconds=build_seconds
    assert store.collections['dish_text'].count()==19 and store.collections['dish_image'].count()==16
    comparisons=[]
    for case in cases:
        old=next(r for r in before['results'] if r['id']==case['id'])
        assert old['query']==case['query']
        parsed=resolve_dish_preferences(case['query'],UserPreferences())
        t=time.perf_counter()
        # Same raw query and empty initial fixture as before. The production
        # retrieval function itself performs the literal requirement resolution.
        rows=retrieve_candidates(store,case['query'],UserPreferences(),candidate_depth=20,retrieval_k=3)
        seconds=time.perf_counter()-t
        returned=[]
        for item in rows:
            record=item['record']; cid=record['concept_id']
            assert record.get('recipe_profile_id')==by_id[item['id']].get('recipe_profile_id')
            label,reason=grade(case,facts(record))
            returned.append(dict(id=item['id'],concept_id=cid,name=record.get('name_vi') or record['name'],
                                 label=label,reason=reason,recipe_profile_id=record.get('recipe_profile_id'),
                                 source_url=record.get('source_url'),source_section=record.get('source_section'),
                                 evidence_scope=record.get('evidence_scope'),candidate=item))
        assert len(returned)==len({r['concept_id'] for r in returned})
        ranked=[r['concept_id'] for r in returned]
        diagnostic=ranking_metrics(ranked,judgments[case['id']])
        # Avoid substituting a concept representative's grade for a returned
        # photograph's unknown temperature/meal assertions.
        if diagnostic is not None:
            assert all(r['label']==judgments[case['id']][r['concept_id']] for r in returned)
        comparison=dict(id=case['id'],query=case['query'],effective_preferences=parsed.model_dump(),
            before_candidates=old['candidates'],after_candidates=returned,after_seconds=seconds,
            representative_label_counts=dict(Counter(str(v) for v in judgments[case['id']].values())),
            metrics=diagnostic,abstained=not returned)
        comparisons.append(comparison)
        print(case['id']+': '+(', '.join(f"{r['name']} [{r['id']}]={r['label']}" for r in returned) or 'ABSTAIN'),flush=True)
    by_case={r['id']:r for r in comparisons}
    assert len(by_case['DEV-01']['after_candidates'])==2 and all(r['label']==1 for r in by_case['DEV-01']['after_candidates'])
    assert by_case['DEV-02']['after_candidates'] and all(r['concept_id']=='goi_cuon_tom_thit' and r['label']==2 for r in by_case['DEV-02']['after_candidates'])
    assert len(by_case['DEV-08']['after_candidates'])==1 and by_case['DEV-08']['after_candidates'][0]['label']==2
    assert by_case['DEV-09']['abstained'] and by_case['DEV-10']['abstained']
    # Keep English/VI name lookups and dietary/dedup regressions visible.
    catalog=json.loads((ROOT/'data/pilot_commons/catalog14.json').read_text(encoding='utf-8'))
    lookups=[]
    for concept in catalog:
        for language,query in [('VI','Món '+concept['name_vi']),('EN',concept['name_en']+' dish')]:
            rows=retrieve_candidates(store,query,UserPreferences(),candidate_depth=20)
            lookups.append(dict(language=language,query=query,expected=concept['concept_id'],
                                top1=rows[0]['record']['concept_id'] if rows else None))
    assert all(r['top1']==r['expected'] for r in lookups)
    for query,prefs in [('Món chay, ưu tiên vegetarian food',UserPreferences(dietary_preferences=['vegetarian'])),
                        ('Món ăn, bắt buộc vegetarian',UserPreferences(strict_constraints={'dietary_preferences':['vegetarian']}))]:
        rows=retrieve_candidates(store,query,prefs)
        assert all(r['record'].get('vegetarian') is not False for r in rows)
        if prefs.strict_constraints.dietary_preferences:
            assert rows==[]
    files=['src/agents/schemas.py','src/data/models.py','src/retrieval/dish_constraints.py',
           'src/retrieval/search.py','src/retrieval/ranking.py','src/ui/chatbot.py']
    result=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),paid_api_calls=0,llm_generation_run=False,
        architecture_unchanged=True,index_rebuilt=not reuse_index,build_seconds=build_seconds,index_update_seconds=index_update_seconds,
        counts={n:c.count() for n,c in store.collections.items()},
        records=19,concepts=14,photo_assets=16,recipe_profiles=3,comparisons=comparisons,
        name_lookups=lookups,source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
        data_sha256=hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest(),
        metric_note='Updated evidence changes qrels; before/after predictions and record-specific labels are retained. No U-to-zero conversion; no overall score across incomplete cases.')
    save(OUT/'results.json',result)
    print(json.dumps(dict(build_seconds=build_seconds,counts=result['counts'],name_lookup_matches=sum(r['top1']==r['expected'] for r in lookups),paid_api_calls=0)),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reuse-index',action='store_true')
    run(reuse_index=parser.parse_args().reuse_index)
