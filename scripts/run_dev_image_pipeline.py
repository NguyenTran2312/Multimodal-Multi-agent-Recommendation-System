"""Run the approved image/combined inputs through the existing graph, locally.

Uses the production UI handler/runtime in retrieval-only mode. The graph stops
after its existing retrieval node; conversational agents/providers are not run.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
import time
from pathlib import Path

from pilot_commons import ROOT, save
from probe_dev_image_queries import fingerprint

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

OUT=ROOT/'evaluation/dev10/image_pipeline'


def checksum(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    from src.ui.chatbot import build_runtime,format_workflow_result,create_app
    from src.retrieval.vector_store import VectorStore
    from src.agents.schemas import UserPreferences
    from evaluation.dev10.evaluate import grade
    from scripts.evaluate_dev_text_repair import facts

    os.chdir(ROOT)
    prepared=json.loads((ROOT/'evaluation/dev10/image_queries/prepared_cases.json').read_text(encoding='utf-8'))
    cases=prepared['cases']
    inputs=[]
    # Freeze runtime inputs without any evaluation-only image identity.
    for case in cases:
        path=ROOT/case['image']
        assert checksum(path)==case['image_sha256']
        inputs.append(dict(id=case['id'],query=case['query'] or '',query_image=case['image'],
                           image_sha256=case['image_sha256'],confirmed_image_concept=None))
    save(OUT/'runtime_inputs.json',dict(frozen_at_utc=datetime.now(timezone.utc).isoformat(),
         identity_labels_supplied=False,inputs=inputs))
    store=VectorStore.open('data/chroma')
    before=fingerprint(store)
    counts_before={n:c.count() for n,c in store.collections.items()}
    runtime=build_runtime(retrieval_only=True)
    nodes=set(runtime.graph.nodes)
    assert nodes=={'__start__','extract','retrieve','profile','trends','style','nutrition','final'}
    rows=[]
    for case in inputs:
        t=time.perf_counter()
        result=runtime.recommend(case['query'],query_image=str(ROOT/case['query_image']))
        seconds=time.perf_counter()-t
        assert not any(k in result for k in ['profile','trends','style','nutrition','recommendations'])
        candidates=result.get('candidates') or []
        assert len({c['record']['concept_id'] for c in candidates})==len(candidates)
        assert all(c['id'].startswith('commons:') for c in candidates)
        row=dict(id=case['id'],status=result['status'],seconds=seconds,
                 effective_preferences=result['preferences'].model_dump(),
                 image_diagnostics=result.get('image_diagnostics'),candidates=candidates,
                 user_facing_output=format_workflow_result(result),
                 relevance_labels=None,metrics=None,
                 relevance_status='PENDING_VISUAL_JUDGMENTS' if candidates else
                      'NEEDS_IMAGE_IDENTITY_CONFIRMATION' if result['status']=='needs_clarification' else
                      'INSUFFICIENT_SAME_VERSION_VISUAL_TEMPERATURE_EVIDENCE')
        rows.append(row)
        print(case['id']+': '+result['status']+'; '+(', '.join(c['record']['name_vi'] for c in candidates) or row['relevance_status']),flush=True)
    by_id={r['id']:r for r in rows}
    assert all(by_id[c]['candidates'] for c in ['DEV-03','DEV-04','DEV-05'])
    assert by_id['DEV-05']['effective_preferences']['dish_form']=='soup'
    assert all(c['record'].get('is_soup') is True for c in by_id['DEV-05']['candidates'])
    assert by_id['DEV-06']['status']=='needs_clarification' and not by_id['DEV-06']['candidates']
    assert by_id['DEV-07']['status']=='no_match' and not by_id['DEV-07']['candidates']
    assert by_id['DEV-07']['image_diagnostics']['reason']=='no_image_record_with_required_evidence'

    # Separate control: the confirmed concept is supplied from evaluation truth.
    # This is NOT an automatic image recognition success or an actual user reply.
    case=next(c for c in cases if c['id']=='DEV-06')
    confirmed=case['evaluation_only_identity']
    controlled=runtime.recommend(case['query'],query_image=str(ROOT/case['image']),confirmed_image_concept=confirmed)
    assert controlled['candidates']
    assert all(c['record']['concept_id']!=confirmed and c['record']['dish_form'] in {'noodle_soup','noodle_dish'}
               for c in controlled['candidates'])
    control=dict(id='DEV-06-CONFIRMATION-CONTROL',input_identity_source='evaluation truth supplied explicitly; not a real user confirmation',
                 automatic_identity_evaluation=False,confirmed_image_concept=confirmed,
                 status=controlled['status'],image_diagnostics=controlled['image_diagnostics'],
                 candidates=controlled['candidates'],user_facing_output=format_workflow_result(controlled))
    print('DEV-06 confirmation control: '+', '.join(c['record']['name_vi'] for c in controlled['candidates']),flush=True)

    # Regression on the five text cases; no original artifacts overwritten.
    approved=json.loads((ROOT/'evaluation/dev10/cases.json').read_text(encoding='utf-8'))
    regressions=[]
    for case in [c for c in approved if c['input_type']=='text']:
        result=runtime.recommend(case['query'])
        candidates=result.get('candidates') or []
        labeled=[dict(id=c['id'],concept_id=c['record']['concept_id'],label=grade(case,facts(c['record']))[0]) for c in candidates]
        regressions.append(dict(id=case['id'],status=result['status'],candidates=labeled))
    assert [[c['label'] for c in r['candidates']] for r in regressions]==[[1,1],[2],[2],[],[]]

    app=create_app(runtime)
    ui=dict(multimodal_input=any(c['type']=='multimodaltextbox' for c in app.config['components']),
            confirmation_choices=len(runtime.image_concepts),
            checked='Gradio construction/config and handler tests; no browser session or paid generation')
    assert ui['multimodal_input'] and ui['confirmation_choices']==14
    app.close()
    after=fingerprint(store)
    assert before==after
    files=list((ROOT/'src').rglob('*.py'))
    output=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),paid_api_calls=0,llm_generation_run=False,
                execution='same compiled graph, interrupt_after=[retrieve]; real local MiniLM/CLIP/Chroma',
                graph_nodes=sorted(nodes),agents_added=0,index_rebuilt=False,query_assets_indexed=False,
                counts_before=counts_before,counts_after={n:c.count() for n,c in store.collections.items()},
                index_sha256_before=before,index_sha256_after=after,
                normalized_data_sha256=checksum(ROOT/'data/normalized/dishes.jsonl'),
                source_sha256={p.relative_to(ROOT).as_posix():checksum(p) for p in files},
                runtime_inputs_sha256=checksum(OUT/'runtime_inputs.json'),
                results=rows,confirmation_control=control,text_regressions=regressions,ui=ui,
                limitations=['No automatic calibrated image identity classifier; hard exclusion requires explicit confirmation.',
                             'No frozen visual relevance judgments or overall ranking metric.',
                             'Cold recipe profile has no linked same-version photograph.',
                             'Conversational LLM agents were not invoked.'])
    save(OUT/'results.json',output)
    print(json.dumps(dict(paid_api_calls=0,index_unchanged=before==after,ui=ui),ensure_ascii=False),flush=True)


if __name__=='__main__':run()
