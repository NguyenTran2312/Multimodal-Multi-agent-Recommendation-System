"""All ten cases: frozen representative evaluation + full-gallery diagnostic."""
from __future__ import annotations

from collections import Counter
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import time

from pilot_commons import ROOT,save
from freeze_dev10 import OUT as FROZEN,verify,sha,read
from probe_dev_image_queries import fingerprint

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
OUT=ROOT/'evaluation/dev10/frozen_run_v1'


def run(*, output_dir=None, allow_source_changes=False, baseline_path=None):
    from src.retrieval.vector_store import VectorStore
    from src.ui.chatbot import format_workflow_result
    from evaluation.dev10.frozen_evaluation import scoped_store,local_runtime,score_rows,metrics_for

    os.chdir(ROOT);manifest=verify();bundle_hash=sha(FROZEN/'manifest.json')
    run_dir=(ROOT/output_dir).resolve() if output_dir else OUT
    assert run_dir.is_relative_to(ROOT/'evaluation/dev10'), 'Output must stay in dev10 evaluation workspace.'
    assert not (run_dir/'results.json').exists(),'Refusing to overwrite completed evaluation; choose a new output directory.'
    source_before={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'src').rglob('*.py')}
    changes={p:dict(before=h,after=source_before.get(p)) for p,h in manifest['source_sha256'].items() if source_before.get(p)!=h}
    changes.update({p:dict(before=None,after=h) for p,h in source_before.items() if p not in manifest['source_sha256']})
    assert not changes or allow_source_changes,'Production source differs from original freeze; pass --allow-source-changes for an explicitly versioned comparison run.'
    eval_paths=[ROOT/'scripts/evaluate_frozen_dev10.py',ROOT/'evaluation/dev10/frozen_evaluation.py']
    evaluator_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in eval_paths}
    assert sha(ROOT/'data/normalized/dishes.jsonl')==manifest['normalized_data_sha256']
    cases=read(FROZEN/'cases.json')['cases'];pools=read(FROZEN/'candidate_pools.json')
    judgments=read(FROZEN/'qrels_visual.json')['judgments']+read(FROZEN/'qrels_text.json')['judgments']
    qrels={c['id']:[j for j in judgments if j['case_id']==c['id']] for c in cases}
    for c in cases:
        assert len(qrels[c['id']])==14 and c['confirmed_image_concept'] is None
        if c['query_image']:assert sha(ROOT/c['query_image'])==c['query_image_sha256']
    run_dir.mkdir(parents=True,exist_ok=True)
    save(run_dir/'runtime_inputs.json',dict(frozen_manifest_sha256=bundle_hash,
        confirmed_identity_supplied=False,inputs=cases,
        main_protocol='Restrict candidates before Chroma ranking to the frozen 14 representatives for each case.',
        diagnostic_protocol='Unchanged full 19-text/16-image gallery; unmatched variants remain unjudged.'))
    store=VectorStore.open('data/chroma');index_before=fingerprint(store)
    counts={n:c.count() for n,c in store.collections.items()}
    assert counts['dish_text']==19 and counts['dish_image']==16
    results={};graph_nodes=None
    for mode in ['frozen_representatives','full_gallery_diagnostic']:
        outputs=[]
        for c in cases:
            view=scoped_store(store,pools[c['id']].values()) if mode=='frozen_representatives' else store
            runtime=local_runtime(view)
            nodes=sorted(runtime.graph.nodes)
            if graph_nodes is None:graph_nodes=nodes
            assert nodes==graph_nodes
            t=time.perf_counter()
            kwargs={'query_image':str(ROOT/c['query_image'])} if c['query_image'] else {}
            response=runtime.recommend(c['query'] or '',**kwargs)
            seconds=time.perf_counter()-t
            assert not any(k in response for k in ['profile','trends','style','nutrition','recommendations'])
            returned=score_rows(response.get('candidates') or [],qrels[c['id']])
            assert len(returned)==len({r['concept_id'] for r in returned})
            if mode=='frozen_representatives':assert all(r['label'] is not None for r in returned)
            metrics,metric_reason=metrics_for(response['status'],returned,qrels[c['id']])
            output=dict(id=c['id'],input_type=c['input_type'],status=response['status'],seconds=seconds,
                query=c['query'],query_image=c['query_image'],confirmed_image_concept=None,
                effective_preferences=response['preferences'].model_dump(),
                image_diagnostics=response.get('image_diagnostics'),user_facing_output=format_workflow_result(response),
                returned=returned,frozen_label_counts=dict(Counter(str(j['label']) for j in qrels[c['id']])),
                u_candidates=[dict(concept_id=j['concept_id'],candidate_id=j['candidate_id'],reason=j['reason']) for j in qrels[c['id']] if j['label']=='U'],
                metrics=metrics,metric_status=metric_reason,
                outcome='NEEDS_CONFIRMATION' if response['status']=='needs_clarification' else
                    'ABSTAIN_VERIFIED_CLOSED_CATALOG_NO_MATCH' if c['id']=='DEV-10' and not returned else
                    'ABSTAIN_INSUFFICIENT_REQUIRED_EVIDENCE' if not returned else 'RETURNED_RANKING')
            outputs.append(output)
            print(mode+' '+c['id']+': '+output['outcome']+'; '+
                  (', '.join(f"{r['name']}={r['label'] if r['label'] is not None else 'UNJUDGED_VARIANT'}" for r in returned) or '[]'),flush=True)
        results[mode]=outputs

    # Separate oracle confirmation control; never include in ten-case metrics.
    c=next(c for c in cases if c['id']=='DEV-06')
    runtime=local_runtime(scoped_store(store,pools[c['id']].values()))
    response=runtime.recommend(c['query'],query_image=str(ROOT/c['query_image']),confirmed_image_concept='pho_ga')
    control_rows=score_rows(response['candidates'],qrels[c['id']])
    assert control_rows and all(r['concept_id']!='pho_ga' and r['label']==2 for r in control_rows)
    control=dict(id='DEV-06-CONFIRMATION-CONTROL',included_in_main_results=False,
        confirmation_source='Evaluation query identity supplied for control, not a new real-user confirmation or automatic classification.',
        status=response['status'],returned=control_rows)
    index_after=fingerprint(store);assert index_before==index_after
    verify();assert sha(FROZEN/'manifest.json')==bundle_hash
    for p,h in source_before.items():assert sha(ROOT/p)==h,p
    for p,h in evaluator_hashes.items():assert sha(ROOT/p)==h,p
    combined=results['frozen_representatives']
    summary=dict(cases_attempted=10,returned_ranking_cases=sum(bool(r['returned']) for r in combined),
        needs_confirmation=[r['id'] for r in combined if r['outcome']=='NEEDS_CONFIRMATION'],
        evidence_abstentions=[r['id'] for r in combined if r['outcome']=='ABSTAIN_INSUFFICIENT_REQUIRED_EVIDENCE'],
        verified_no_match=[r['id'] for r in combined if r['outcome']=='ABSTAIN_VERIFIED_CLOSED_CATALOG_NO_MATCH'],
        all_qrel_counts=manifest['main_label_counts'],returned_label_counts=dict(Counter(str(x['label']) for r in combined for x in r['returned'])),
        full_ranking_metrics_available_for=[r['id'] for r in combined if r['metrics'] is not None],
        aggregate_metric=None,aggregate_exclusion='U in frozen qrels and DEV-06 clarification; no average pretending all ten have complete ranked outcomes.')
    result=dict(timestamp_utc=datetime.now(timezone.utc).isoformat(),
        frozen_version=manifest['version'],frozen_manifest_sha256=bundle_hash,paid_api_calls=0,
        llm_generation_run=False,graph_nodes=graph_nodes,agents_added=0,production_changed=bool(changes),index_rebuilt=False,
        source_changes_from_freeze=changes,source_sha256=source_before,evaluator_sha256=evaluator_hashes,
        normalized_data_sha256=manifest['normalized_data_sha256'],index_sha256_before=index_before,index_sha256_after=index_after,
        index_counts=counts,results=results,confirmation_control=control,separate_recipe_label=read(FROZEN/'separate_recipe_label.json'),summary=summary)
    save(run_dir/'results.json',result)
    if baseline_path:
        baseline_file=(ROOT/baseline_path).resolve()
        baseline=read(baseline_file)
        assert baseline['frozen_manifest_sha256']==bundle_hash
        assert baseline['normalized_data_sha256']==result['normalized_data_sha256']
        assert baseline['index_sha256_after']==result['index_sha256_before']
        assert baseline['graph_nodes']==result['graph_nodes']
        comparisons={}
        for mode,after_rows in results.items():
            comparisons[mode]=[]
            for after in after_rows:
                before=next(x for x in baseline['results'][mode] if x['id']==after['id'])
                assert before['query']==after['query'] and before['query_image']==after['query_image']
                def compact(row):
                    return dict(status=row['status'],outcome=row['outcome'],
                        ranking=[{k:x[k] for k in ['id','concept_id','name','label','judgment_status']} for x in row['returned']],
                        metrics=row['metrics'],metric_status=row['metric_status'],
                        known_zero_returned=sum(x['label']==0 for x in row['returned']))
                old,new=compact(before),compact(after)
                comparisons[mode].append(dict(id=after['id'],before=old,after=new,changed=old!=new))
        save(run_dir/'comparison.json',dict(baseline_file=baseline_file.relative_to(ROOT).as_posix(),
            baseline_sha256=sha(baseline_file),frozen_manifest_sha256=bundle_hash,
            comparisons=comparisons,summary_before=baseline['summary'],summary_after=summary))
    print(json.dumps(summary,ensure_ascii=False),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir')
    parser.add_argument('--allow-source-changes',action='store_true')
    parser.add_argument('--baseline')
    args=parser.parse_args()
    run(output_dir=args.output_dir,allow_source_changes=args.allow_source_changes,baseline_path=args.baseline)
