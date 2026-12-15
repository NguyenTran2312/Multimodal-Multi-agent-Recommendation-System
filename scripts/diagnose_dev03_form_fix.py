"""Inspect generic form signal locally; no labels are given to CLIP."""
import os
from datetime import datetime,timezone
from pilot_commons import ROOT,save

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

if __name__=='__main__':
    from src.retrieval.vector_store import VectorStore
    from src.retrieval.image_query import FORM_PROMPTS,MIN_FORM_SIMILARITY,MIN_FORM_MARGIN,image_form_signal
    from freeze_dev10 import read,sha,verify
    os.chdir(ROOT);verify()
    out=ROOT/'evaluation/dev10/dev03_fix'
    # Save policy before reading its query scores. No sweep/label optimization.
    save(out/'form_policy.json',dict(prompts=FORM_PROMPTS,minimum_similarity=MIN_FORM_SIMILARITY,
        minimum_margin=MIN_FORM_MARGIN,nearest_gallery_form_must_agree=True,
        scope='image-only inputs; no exact identity inference',timestamp_utc=datetime.now(timezone.utc).isoformat()))
    baseline=ROOT/'evaluation/dev10/frozen_run_v1/results.json'
    if not (out/'before_results.json').exists():
        import shutil
        shutil.copyfile(baseline,out/'before_results.json')
    store=VectorStore.open('data/chroma')
    cases=read(ROOT/'evaluation/dev10/frozen_v1/cases.json')['cases']
    rows=[]
    for case in [c for c in cases if c['input_type']=='image']:
        signal=image_form_signal(store.image_embedder,ROOT/case['query_image'])
        rows.append(dict(id=case['id'],signal=signal))
        print(case['id'],signal,flush=True)
    save(out/'diagnosis.json',dict(policy_sha256=sha(out/'form_policy.json'),baseline_sha256=sha(baseline),
                                 paid_api_calls=0,signals=rows))
