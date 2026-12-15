"""Run approved PF48 once, journaling outputs before labels enter analysis."""
from __future__ import annotations

import argparse
from collections import defaultdict
import datetime
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from evaluation.heldout48_postfix.benchmark import (
    ExperimentStore,primary_rank,rank_summary,policy_checks,sha256,verify_hashes,write_json,
)


def check_frozen():
    frozen=ROOT/'evaluation/heldout48_postfix/frozen_v1'
    manifest=json.loads((frozen/'FREEZE_MANIFEST.json').read_text(encoding='utf-8'))
    assert manifest['status']=='APPROVED_FROZEN_EXECUTION_AUTHORIZED' and manifest['execution_authorized']
    verify_hashes(frozen,manifest['files_sha256'])
    verify_hashes(ROOT,manifest['original_inputs_sha256'])
    verify_hashes(ROOT,manifest['runner_and_source_sha256'])
    verify_hashes(ROOT,manifest['model_files_sha256'])
    assert subprocess.check_output([sys.executable,'-m','pip','freeze','--all'],text=True).splitlines()==manifest['pip_freeze']
    return frozen,manifest


def clean(value):
    if hasattr(value,'model_dump'):return clean(value.model_dump())
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [clean(v) for v in value]
    return value


def workflow_for(store):
    from src.agents.schemas import UserPreferences
    from src.retrieval.dish_constraints import resolve_dish_preferences
    from src.ui.chatbot import retrieve_candidates
    from src.workflow.recommendation import RecommendationWorkflow,CompiledGraphWorkflow,build_recommendation_graph
    def forbidden(*a,**kw):raise AssertionError('Conversational agents/web are not allowed in PF48')
    workflow=RecommendationWorkflow(preference_extractor=lambda q:resolve_dish_preferences(q,UserPreferences()),
        retrieve=lambda q,p,**kw:retrieve_candidates(store,q,p,candidate_depth=20,retrieval_k=3,**kw),
        profile_agent=forbidden,trend_agent=forbidden,style_agent=forbidden,nutrition_agent=forbidden,recommender=forbidden)
    return CompiledGraphWorkflow(build_recommendation_graph(workflow),retrieval_only=True)


def analyze(observations,cases,frozen,output,seed):
    """All model calls and the raw output journal are already closed here."""
    import numpy as np
    qrels=json.loads((frozen/'qrels_proposed.json').read_text(encoding='utf-8'))['judgments']
    labels={x['case_id']:x for x in json.loads((frozen/'policy_labels_proposed.json').read_text(encoding='utf-8'))['labels']}
    by_case={c['id']:c for c in cases}
    ranking=rank_summary(observations,cases,qrels,seed=seed)
    selected=[r for r in observations if r['phase']=='warm' and r['repeat']==0 and r['case_id'] in labels]
    policies=[{'case_id':r['case_id'],'method':r['method'],'slice':by_case[r['case_id']]['slice'],
        'actual_status':r['status'],'expected_status':labels[r['case_id']]['expected_decision'],
        'returned_count':len(r['candidates']),'checks':policy_checks(r,labels[r['case_id']])} for r in selected]
    repeats=defaultdict(list)
    for row in observations:
        repeats[row['case_id'],row['method']].append((row['status'],[c['id'] for c in row['candidates']]))
    stable=all(all(x==values[0] for x in values) for values in repeats.values())
    latency={}
    for m in ('T','M','C'):
        latency[m]={}
        for phase in ('first_pass','warm'):
            for track in ('ranking','policy'):
                values=[r['seconds'] for r in observations if r['method']==m and r['phase']==phase and
                        (by_case[r['case_id']]['slice']=='ranking')==(track=='ranking')]
                latency[m][phase+'_'+track]={'count':len(values),'median_ms':float(np.median(values)*1000),
                    'mean_ms':float(np.mean(values)*1000),'min_ms':min(values)*1000,'max_ms':max(values)*1000}
    # Identical user-facing content within a case is adjudicated once, without method names in packet.
    grouped={}
    for row in selected:
        content={k:row.get(k) for k in ['case_id','query','status','formatted_response','preferences','policy_diagnostics']}
        content['candidates']=[{'id':c['id'],'record':c.get('record',{})} for c in row['candidates']]
        key=json.dumps(content,ensure_ascii=False,sort_keys=True)
        grouped.setdefault(key,{'content':content,'methods':[]})['methods'].append(row['method'])
    items=list(grouped.values());random.Random(seed).shuffle(items)
    packet=[];mapping=[]
    for i,item in enumerate(items,1):
        code=f'B{i:03d}';content=item['content'];label=labels[content['case_id']]
        packet.append({'blind_id':code,**content,'expected_decision':label['expected_decision'],
                       'required_response_content':label['required_response_content'],
                       'must_not_infer':label.get('must_not_infer',[])})
        mapping.append({'blind_id':code,'case_id':content['case_id'],'methods':item['methods']})
    write_json(output/'content_review_packet.json',{'status':'PENDING_SEMANTIC_ADJUDICATION','independent_human_review':False,'groups':packet})
    write_json(output/'content_review_key.json',mapping)
    result={'ranking':ranking,'policy_mechanical':policies,'semantic_content_review':'PENDING_SEPARATE_ANALYSIS',
        'latency':latency,'repeat_rankings_and_status_identical':stable,
        'runtime_error_count':sum(r['status']=='error' for r in observations),
        'generated_agent_assertions':'NOT_ASSESSED_NO_AGENTS','observation_count':len(observations)}
    write_json(output/'results.json',result)
    return result


def child(index,output):
    import numpy as np
    from src.embeddings.text import TextEmbedder
    from src.embeddings.image import ImageEmbedder
    from src.retrieval.vector_store import VectorStore
    from src.data.vietnamese import build_clip_text
    from src.ui.chatbot import format_workflow_result
    frozen,manifest=check_frozen();config=manifest['run_config']
    # Keep only runtime inputs; positive maps/policy gold criteria are never passed to a model/workflow.
    cases=[{k:c[k] for k in ['id','query','slice','language','intent_group']} for c in
           json.loads((frozen/'cases.json').read_text(encoding='utf-8'))['cases']]
    by_case={c['id']:c for c in cases};specs=manifest['model_specs'];setup={}
    start=time.perf_counter();text=TextEmbedder(specs[0]['path']);_=text.model
    setup['minilm_load_seconds']=time.perf_counter()-start;print('MiniLM loaded',flush=True)
    start=time.perf_counter();image=ImageEmbedder(specs[1]['path']);_=image.backend
    setup['clip_load_seconds']=time.perf_counter()-start;print('CLIP loaded',flush=True)
    start=time.perf_counter();backend=VectorStore.open(index,text_embedder=text,image_embedder=image)
    setup['copied_index_open_seconds']=time.perf_counter()-start
    inventory=json.loads((frozen/'corpus_inventory.json').read_text(encoding='utf-8'))
    counts={n:c.count() for n,c in backend.collections.items()}
    assert counts==inventory['last_verified_index_counts'],counts
    expected_ids=defaultdict(set)
    for r in inventory['records']:
        family=r['collection_family'];expected_ids[family+'_text'].add(r['id'])
        if family!='dish' or r['actual_photo_available']:expected_ids[family+'_image'].add(r['id'])
    reps={};calibration={}
    for name,col in backend.collections.items():
        rows=col.get(include=['embeddings','metadatas','documents'])
        assert set(rows['ids'])==expected_ids.get(name,set()),f'Membership mismatch {name}'
        dim=384 if name.endswith('_text') else 512
        raw_config=col.configuration
        assert raw_config['hnsw']['space']=='l2'
        configs={k:v for k,v in raw_config.items() if k!='embedding_function'}
        configs['embedding_function']={'class':type(raw_config.get('embedding_function')).__name__,'used':False}
        data={i:{'metadata':m,'document':d,'vector':list(map(float,v))} for i,m,d,v in
              zip(rows['ids'],rows['metadatas'],rows['documents'],rows['embeddings'])}
        assert all(len(r['vector'])==dim for r in data.values())
        reps[name]={'dimension':dim,'distance':'squared_l2','configuration':configs,'rows':data}
        if data:
            first=sorted(data)[0];q=np.asarray(data[first]['vector'],dtype=np.float32)
            actual=col.query(query_embeddings=[q.tolist()],n_results=len(data),include=['distances'])
            errors=[abs(float(np.dot(np.asarray(data[i]['vector'],dtype=np.float32)-q,
                       np.asarray(data[i]['vector'],dtype=np.float32)-q))-d)
                    for i,d in zip(actual['ids'][0],actual['distances'][0])]
            assert len(errors)==len(data) and max(errors)<1e-5
            calibration[name]={'count':len(errors),'max_absolute_l2_error':max(errors)}
        if name in {'dish_text','dish_image'}:
            # Validate the native filtered path before any measured PF48 call.
            ids=config['ranking_ids'];q=np.asarray(data[ids[0]]['vector'],dtype=np.float32)
            native=col.query(query_embeddings=[q.tolist()],n_results=len(ids),
                where={'id':{'$in':ids}},include=['distances'])
            assert set(native['ids'][0])==set(ids), f'Filtered native index not ready: {name}'
            errors=[]
            for item_id,distance in zip(native['ids'][0],native['distances'][0]):
                delta=np.asarray(data[item_id]['vector'],dtype=np.float32)-q
                errors.append(abs(float(np.dot(delta,delta))-distance))
            assert max(errors)<1e-5
            calibration[name+'_ranking14_filter']={'count':len(ids),'max_absolute_l2_error':max(errors)}
    raw_records={r['id']:r for r in [json.loads(s) for s in
        (ROOT/'data/normalized/dishes.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]}
    start=time.perf_counter();controls={}
    for i,row in reps['dish_image']['rows'].items():
        document=build_clip_text(raw_records[i]);assert document==row['document']
        controls[i]=image.embed_text(document)
    setup['clip_text_control16_encoding_seconds']=time.perf_counter()-start
    reps['control']={'dimension':512,'distance':'squared_l2_exact_float32',
        'rows':{i:{'document':reps['dish_image']['rows'][i]['document'],'vector':v} for i,v in controls.items()}}
    assert len(controls)==16
    for i in config['ranking_ids']:
        assert reps['dish_text']['rows'][i]['metadata']==reps['dish_image']['rows'][i]['metadata']
    write_json(output/'representations.json',reps)
    write_json(output/'setup.json',{'seconds':setup,'collection_counts':counts,'backend_calibration':calibration,
        'freeze_manifest_sha256':sha256(frozen/'FREEZE_MANIFEST.json'),
        'representations_sha256':sha256(output/'representations.json'),
        'torch_threads':__import__('torch').get_num_threads(),'cpu':__import__('platform').processor(),
        'cpu_only':not __import__('torch').cuda.is_available(),'model_specs':specs,
        'environment':{k:os.environ.get(k) for k in ['HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','ANONYMIZED_TELEMETRY']}})
    ranking={m:ExperimentStore(backend,m,ranking_ids=config['ranking_ids'],control_vectors=controls) for m in ('T','M','C')}
    policy={m:ExperimentStore(backend,m,control_vectors=controls) for m in ('T','M','C')}
    workflows={m:workflow_for(s) for m,s in policy.items()}
    observations=[]
    with (output/'observations.jsonl').open('x',encoding='utf-8') as journal:
        for n,entry in enumerate(config['schedule']):
            case=by_case[entry['case_id']];is_rank=case['slice']=='ranking'
            view=(ranking if is_rank else policy)[entry['method']];view.trace.clear();start=time.perf_counter()
            try:
                if is_rank:
                    result={'status':'primary_raw_ranking','preferences':{},'candidates':primary_rank(view,case['query'])}
                else:
                    result=workflows[entry['method']].recommend(case['query'])
                seconds=time.perf_counter()-start
                message='' if is_rank else format_workflow_result(result)
                row=clean({**entry,'sequence':n,'scope':view.scope,'query':case['query'],'seconds':seconds,
                    'status':result['status'],'preferences':result.get('preferences',{}),
                    'policy_diagnostics':result.get('policy_diagnostics'),'image_diagnostics':result.get('image_diagnostics'),
                    'clarification':result.get('clarification'),'evidence_message':result.get('evidence_message'),
                    'formatted_response':message,'candidates':result.get('candidates',[]),'trace':list(view.trace)})
                allowed=set(config['ranking_ids']) if is_rank else set().union(*expected_ids.values())
                assert all(c['id'] in allowed for c in row['candidates'])
            except Exception as exc:
                row={**entry,'sequence':n,'scope':view.scope,'query':case['query'],'seconds':time.perf_counter()-start,
                     'status':'error','error_type':type(exc).__name__,'error':str(exc),'preferences':{},
                     'candidates':[],'formatted_response':'','trace':list(view.trace)}
            observations.append(row);journal.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n');journal.flush()
            if (n+1)%48==0:print(f'{n+1}/{len(config["schedule"])} observations',flush=True)
    summary=analyze(observations,cases,frozen,output,config['seed'])
    assert summary['ranking']['complete_case_ids']==config['complete_ranking_ids']
    print(json.dumps({'ranking':summary['ranking']['aggregate'],'contrasts':summary['ranking']['paired_ndcg3'],
                      'runtime_error_count':summary['runtime_error_count'],'repeat_stable':summary['repeat_rankings_and_status_identical']}),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--child-index')
    parser.add_argument('--output',default='evaluation/heldout48_postfix/run_v1');args=parser.parse_args();output=ROOT/args.output
    if args.child_index:child(args.child_index,output);return
    frozen,manifest=check_frozen();output.mkdir(parents=True,exist_ok=False)
    write_json(output/'ATTEMPT.json',{'status':'STARTED','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'freeze_manifest_sha256':sha256(frozen/'FREEZE_MANIFEST.json'),'command':sys.argv})
    env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',ANONYMIZED_TELEMETRY='False',
        HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_IMPLICIT_TOKEN='1',HF_HUB_DISABLE_XET='1',
        GRADIO_ANALYTICS_ENABLED='False',LANGCHAIN_TRACING_V2='false',LANGSMITH_TRACING='false',
        PYTHONDONTWRITEBYTECODE='1',TOKENIZERS_PARALLELISM='false')
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='pf48_') as tmp:
        index=Path(tmp)/'chroma';shutil.copytree(ROOT/'data/chroma',index)
        with (output/'execution.log').open('x',encoding='utf-8') as log:
            process=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--child-index',str(index),
                '--output',str(output)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    check_frozen()
    write_json(output/'COMPLETION.json',{'exit_code':process.returncode,'elapsed_parent_seconds':time.perf_counter()-start,
        'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'temporary_index_removed':True,
        'original_inputs_verified':len(manifest['original_inputs_sha256']),
        'artifacts_sha256':{p.name:sha256(p) for p in output.iterdir() if p.is_file()}})
    print(json.dumps({'exit_code':process.returncode,'output':str(output)}));raise SystemExit(process.returncode)


if __name__=='__main__':main()
