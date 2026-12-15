"""Execute visible dev cases through free local production retrieval on a copied index.

No heldout cases/labels, paid agents, data/index writes or model downloads.
Parent/child separation permits Windows Chroma handles to close before cleanup.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2,
        default=lambda x:x.model_dump(), allow_nan=False)+'\n', encoding='utf-8')


def check_protected():
    baseline = json.loads((ROOT/'docs/review/ROBUSTNESS_DEV_FIX_BASELINE.json').read_text(encoding='utf-8'))['files_sha256']
    allowed = {'src/agents/schemas.py','src/retrieval/dish_constraints.py','src/ui/chatbot.py','src/workflow/recommendation.py'}
    bad = [p for p,h in baseline.items() if p not in allowed and sha(ROOT/p)!=h]
    if bad:
        raise ValueError(f'Unexpected original-file changes: {bad}')
    return len(baseline)-len(allowed)


def child(index, output):
    from src.embeddings.text import TextEmbedder
    from src.embeddings.image import ImageEmbedder
    from src.retrieval.vector_store import VectorStore
    from src.ui.chatbot import retrieve_candidates, format_workflow_result
    from src.retrieval.dish_constraints import resolve_dish_preferences
    from src.agents.schemas import UserPreferences
    from src.workflow.recommendation import RecommendationWorkflow, CompiledGraphWorkflow, build_recommendation_graph
    specs = json.loads((ROOT/'data/pilot_commons/models.json').read_text(encoding='utf-8'))
    store = VectorStore.open(index, text_embedder=TextEmbedder(specs[0]['path']), image_embedder=ImageEmbedder(specs[1]['path']))
    def forbidden(*a,**kw): raise AssertionError('Agents are disabled in dev retrieval check')
    workflow = RecommendationWorkflow(preference_extractor=lambda q:resolve_dish_preferences(q,UserPreferences()),
        retrieve=lambda q,p,**kw:retrieve_candidates(store,q,p,**kw), profile_agent=forbidden,
        trend_agent=forbidden,style_agent=forbidden,nutrition_agent=forbidden,recommender=forbidden)
    runtime = CompiledGraphWorkflow(build_recommendation_graph(workflow),retrieval_only=True)
    cases_path = ROOT/'evaluation/dev_robustness/v1/cases.json'
    cases = json.loads(cases_path.read_text(encoding='utf-8'))['cases']
    rows = []
    for case in cases:
        result = runtime.recommend(case['query'])
        row = {'case_id':case['id'],'query':case['query'],'expected_status':case['expected'],
            'actual_status':result['status'],'passed':case['expected']==result['status'],
            'preferences':result.get('preferences'), 'policy_diagnostics':result.get('policy_diagnostics'),
            'formatted_response':format_workflow_result(result),
            'returned':[{'id':c['id'],'concept_id':c['record'].get('concept_id'),
                         'name':c['record'].get('name_vi') or c['record'].get('name')} for c in result.get('candidates',[])]}
        if case.get('reason'):
            row['passed'] = row['passed'] and result.get('policy_diagnostics',{}).get('reason')==case['reason']
        if case['expected']!='retrieval_only':
            row['passed'] = row['passed'] and not row['returned']
        rows.append(row)
        print(case['id'],row['actual_status'],row['passed'],flush=True)
    sources = list((ROOT/'src').rglob('*.py'))+[Path(__file__),cases_path]
    write(output/'results.json',{'status':'DEV_DIAGNOSTIC_NOT_HELDOUT','model_specs':specs,
        'collection_counts':{n:c.count() for n,c in store.collections.items()},
        'source_sha256':{p.relative_to(ROOT).as_posix():sha(p) for p in sources},
        'passed':sum(r['passed'] for r in rows),'total':len(rows),'outcomes':rows,
        'limitations':'Visible dev cases, single pass, current full index; status/guard checks only, no relevance or generalization scores.'})
    if not all(r['passed'] for r in rows):
        raise SystemExit(1)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--child-index')
    parser.add_argument('--output',default='evaluation/dev_robustness/v1/local_run_v1')
    args=parser.parse_args()
    output=ROOT/args.output
    if args.child_index:
        child(args.child_index,output)
        return
    protected=check_protected()
    output.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
        ANONYMIZED_TELEMETRY='False',GRADIO_ANALYTICS_ENABLED='False',PYTHONDONTWRITEBYTECODE='1',
        LANGCHAIN_TRACING_V2='false',LANGSMITH_TRACING='false',TOKENIZERS_PARALLELISM='false')
    with tempfile.TemporaryDirectory(prefix='dev_robustness_') as tmp:
        index=Path(tmp)/'chroma'
        shutil.copytree(ROOT/'data/chroma',index)
        with (output/'execution.log').open('x',encoding='utf-8') as log:
            process=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--child-index',str(index),
                '--output',str(output)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    assert check_protected()==protected
    write(output/'COMPLETION.json',{'exit_code':process.returncode,'temporary_index_removed':True,
        'protected_original_files_verified':protected,'completed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'files_sha256':{p.name:sha(p) for p in output.iterdir() if p.is_file()}})
    print(json.dumps({'exit_code':process.returncode,'output':str(output),'protected_files':protected}))
    raise SystemExit(process.returncode)


if __name__=='__main__':
    main()
