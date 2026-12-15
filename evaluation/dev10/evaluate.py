"""Evidence-bounded dev evaluation; no production changes or paid calls.

Snapshot labels are assistant-assisted judgments for the CURRENT Commons
variants. They are not user-reviewed qrels for the missing recipe profiles.
Image/combined placeholders are not run and are never converted to U labels.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from pilot_commons import ROOT, save

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
OUT = ROOT / 'evaluation/dev10'

SOUPS = {'pho_bo', 'pho_ga', 'bun_bo_hue', 'bun_rieu_cua', 'hu_tieu_nam_vang_nuoc'}
UNRESOLVED_LIQUID_ROLE = {'mi_quang', 'cao_lau'}
ROLLS = {'goi_cuon_tom_thit', 'banh_cuon_nhan_thit'}


def grade(case: dict, evidence: dict) -> tuple[int | str, str]:
    if case['input_type'] != 'text':
        raise ValueError('Missing query image is an input blocker, not a U relevance label.')
    required = case['main'] + case['hard']
    failed = [key for key in required if evidence.get(key) is False]
    if failed:
        return 0, 'Confirmed main-need or hard-constraint mismatch: ' + ', '.join(failed)
    unknown = [key for key in required if evidence.get(key) is None]
    if unknown:
        return 'U', 'Insufficient evidence for main need or hard constraint: ' + ', '.join(unknown)
    soft_missing = [key for key in case['soft'] if evidence.get(key) is not True]
    if soft_missing:
        return 1, 'Main need satisfied; soft preferences unsupported or mismatched: ' + ', '.join(soft_missing)
    return 2, 'Main need and all hard constraints supported; no unmet soft preferences.'


def ranking_metrics(ranking: list[str], labels: dict[str, int | str], k=3) -> dict | None:
    if any(value == 'U' for value in labels.values()):
        return None
    relevant = {key for key, value in labels.items() if value in {1, 2}}
    if not relevant:
        return None  # No-match is evaluated by abstention, not zero-filled nDCG.
    gains = [2 ** labels[key] - 1 for key in ranking[:k]]
    dcg = sum(gain / math.log2(index + 2) for index, gain in enumerate(gains))
    ideal = sorted((2 ** value - 1 for value in labels.values()), reverse=True)[:k]
    idcg = sum(gain / math.log2(index + 2) for index, gain in enumerate(ideal))
    return dict(ndcg_at_3=dcg/idcg, precision_at_3=sum(key in relevant for key in ranking[:k])/k,
                recall_at_3=sum(key in relevant for key in ranking[:k])/len(relevant),
                mrr_at_3=next((1/(i+1) for i,key in enumerate(ranking[:k]) if key in relevant), 0.0))


def snapshot():
    catalog = json.loads((ROOT / 'data/pilot_commons/catalog14.json').read_text(encoding='utf-8'))
    records = [json.loads(line) for line in (ROOT / 'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len(catalog) == 14 and len(records) == 16
    approved = SOUPS | UNRESOLVED_LIQUID_ROLE | ROLLS | {'bun_cha', 'bun_thit_nuong', 'banh_xeo', 'com_tam_suon', 'banh_mi_kep'}
    assert {c['concept_id'] for c in catalog} == approved, 'Requalify the frozen dev judgments if the concept universe changes.'
    assert all(record.get('spicy') is None for record in records)
    assert all(not record.get('serving_temperature') and not record.get('recipe_profile_id') for record in records)
    visual = json.loads((ROOT / 'data/pilot_commons/visual_review14.json').read_text(encoding='utf-8'))
    evidence = {}
    for concept in catalog:
        cid = concept['concept_id']
        assets = [record for record in records if record['concept_id'] == cid]
        assert assets
        # Classification uses source identity + recorded visual review, not a
        # prediction or the observed retrieval rank. Small-broth dishes remain U.
        soup = True if cid in SOUPS else None if cid in UNRESOLVED_LIQUID_ROLE else False
        evidence[cid] = dict(name=concept['name_vi'], noodle_soup=soup, roll=cid in ROLLS,
            served_hot=None, served_cold_or_room=None, light_meal_fit=None,
            delicate_flavor=None, low_spice_confirmed=None, sushi_nigiri=False,
            source_records=[r['id'] for r in assets], source_urls=[r['source_url'] for r in assets],
            visual_review=[row for row in visual['assets'] if row['concept_id'] == cid],
            scope='Current admitted Commons variants only; no transfer of recipe temperature/light-meal claims.',
            uncertainty='Serving temperature and low-spice confirmation absent; photo appearance is not temperature/spice evidence.',
            format_basis='Verified dish identity and visual-review shape/broth; separate dipping liquids are not noodle soup. Mi Quang/Cao lau low-broth boundary is unresolved.')
    return catalog, records, evidence


def run():
    os.chdir(ROOT)
    cases = json.loads((OUT / 'cases.json').read_text(encoding='utf-8'))
    catalog, records, evidence = snapshot()
    frozen = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((ROOT/'src').rglob('*.py'))}
    data_hash = hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest()
    annotation_rows = []
    labels_by_case = {}
    for case in cases:
        labels_by_case[case['id']] = {}
        for concept in catalog:
            cid = concept['concept_id']
            if case['input_type'] != 'text':
                label, reason = None, 'NOT_RUN: original independent query image is still a placeholder.'
            else:
                label, reason = grade(case, evidence[cid])
                labels_by_case[case['id']][cid] = label
            annotation_rows.append(dict(query_id=case['id'], concept_id=cid, label=label,
                reason=reason, evidence_refs=evidence[cid]['source_records'],
                source_urls=evidence[cid]['source_urls'],
                scope='current catalog photo variants; recipe version alignment incomplete' if case.get('recipe_scope_required') else 'current closed 14-concept catalog'))
    # Freeze evidence and judgments BEFORE fetching this run's rankings.
    save(OUT/'candidate_evidence.json', evidence)
    save(OUT/'judgments.json', dict(annotator='assistant, evidence-based dev judgments; not user-reviewed human ground truth',
         rubric_source='approved_design.md', no_paid_judge_calls=True,
         labels_frozen_before_current_ranking=True, rows=annotation_rows))

    from src.agents.schemas import UserPreferences
    from src.retrieval.vector_store import VectorStore
    from src.ui.chatbot import retrieve_candidates, classify_intent
    store = VectorStore.open('data/chroma')
    results = []
    for case in cases:
        if case['input_type'] != 'text':
            results.append(dict(id=case['id'], status='not_run_missing_query_image_and_input_path',
                                query=case['query'], image=case['image'], missing=case['missing'], candidates=None))
            print(case['id'] + ': NOT_RUN; missing query image / image-input runtime', flush=True)
            continue
        started = time.perf_counter()
        prefs = UserPreferences()
        candidates = retrieve_candidates(store, case['query'], prefs, candidate_depth=20, retrieval_k=3)
        seconds = time.perf_counter() - started
        returned = []
        for candidate in candidates:
            cid = candidate['record'].get('concept_id')
            assert cid in evidence
            returned.append(dict(id=candidate['id'], concept_id=cid, name=evidence[cid]['name'],
                                 label=labels_by_case[case['id']][cid],
                                 reason=grade(case, evidence[cid])[1], candidate=candidate))
        assert len({row['concept_id'] for row in returned}) == len(returned)
        labels = labels_by_case[case['id']]
        metrics = ranking_metrics([r['concept_id'] for r in returned], labels)
        results.append(dict(id=case['id'], status='ran_retrieval_current_snapshot', query=case['query'],
            approved_recipe_scope_aligned=not bool(case.get('recipe_scope_required')),
            missing=case['missing'], intent=classify_intent(case['query']),
            runtime_preferences=prefs.model_dump(),
            parser_note='No LLM extraction run. Current preference schema cannot express dish form, serving temperature, low-spice confirmation or required concept. Query is passed unchanged; unsupported requirements are evaluated after retrieval, not silently injected as new filters.',
            required_attributes=case['main']+case['hard'], soft_attributes=case['soft'],
            seconds=seconds, candidates=returned,
            label_counts=dict(Counter(str(value) for value in labels.values())),
            returned_label_counts=dict(Counter(str(row['label']) for row in returned)),
            known_zero_returned=sum(row['label']==0 for row in returned),
            unknown_returned=sum(row['label']=='U' for row in returned),
            current_snapshot_diagnostic_metrics=metrics,
            metric_scope_note='Any metrics are only current-photo-variant diagnostics; DEV-01/02/08 approved recipe profiles are not linked. No aggregate approved-dev metric is reported.',
            expected_abstention=True if case['id'] in {'DEV-08','DEV-09','DEV-10'} else None,
            abstained=len(returned)==0))
        print(f"{case['id']}: " + ', '.join(f"{r['name']}={r['label']}" for r in returned), flush=True)
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in frozen.items())
    assert hashlib.sha256((ROOT/'data/normalized/dishes.jsonl').read_bytes()).hexdigest()==data_hash
    report = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), paid_api_calls=0,
        llm_generation_run=False, production_source_unchanged=True, catalog_unchanged=True,
        source_sha256=frozen, data_sha256=data_hash, evaluated_text_cases=5,
        input_blocked_cases=5, judgments_count=70, blocked_judgment_slots=70,
        judgment_counts=dict(Counter(str(row['label']) for row in annotation_rows if row['label'] is not None)),
        aggregate_ranking_metrics=None,
        aggregate_exclusion_reason='Missing independent query images; missing approved recipe-profile alignment; unresolved U labels; no-match query has no positive qrels.',
        results=results)
    save(OUT/'results.json', report)
    print(json.dumps({k:report[k] for k in ['evaluated_text_cases','input_blocked_cases','judgments_count','judgment_counts','paid_api_calls']}), flush=True)


if __name__ == '__main__':
    run()
