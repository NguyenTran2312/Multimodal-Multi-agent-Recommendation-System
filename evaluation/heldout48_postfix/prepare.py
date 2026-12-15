"""Freeze explicitly approved PF48 artifacts and run configuration without querying."""
import datetime
import json
import platform
import random
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from evaluation.heldout48_postfix.benchmark import sha256,verify_hashes,write_json,freeze_bundle


def main():
    base=ROOT/'evaluation/heldout48_postfix';proposal=base/'proposal_v1'
    draft=json.loads((proposal/'manifest_proposed.json').read_text(encoding='utf-8'))
    original=json.loads((base/'pre_run_baseline.json').read_text(encoding='utf-8'))
    verify_hashes(ROOT,original)
    verify_hashes(ROOT,draft['baseline_inputs_sha256'])
    verify_hashes(proposal,draft['proposal_files_sha256'])
    verify_hashes(ROOT,draft['model_files_sha256'])
    cases=json.loads((proposal/'cases.json').read_text(encoding='utf-8'))['cases']
    judgments=json.loads((proposal/'qrels_proposed.json').read_text(encoding='utf-8'))['judgments']
    ids=[c['candidate_id'] for c in json.loads((proposal/'candidate_evidence.json').read_text(encoding='utf-8'))['candidates']]
    complete=[c['id'] for c in cases if c['slice']=='ranking' and
              all(j['proposed_label'] in {0,1,2} for j in judgments if j['case_id']==c['id'])]
    assert len(cases)==48 and len(judgments)==280 and len(complete)==20 and len(ids)==14
    rng=random.Random(20261215);schedule=[]
    for phase,repeats in [('first_pass',1),('warm',3)]:
        for repeat in range(repeats):
            for case in cases:
                methods=['T','M','C'];rng.shuffle(methods)
                schedule.extend(dict(phase=phase,repeat=repeat,case_id=case['id'],method=m) for m in methods)
    config={'seed':20261215,'bootstrap_draws':10000,'ranking_ids':ids,'ranking_depth':14,
        'policy_depth':20,'output_k':3,'fusion_weights':[1.,1.],'complete_ranking_ids':complete,'schedule':schedule,
        'primary_scope':'same14dish representatives before raw-query search, empty preferences',
        'policy_scope':'all original production collections; original intent/parser/policy, interrupt after retrieve',
        'caption_control':'Only dish_image vectors replaced by in-memory CLIP text of its existing16IDs; all other stored channels unchanged',
        'tie_order':'exact distance ascending, then primary representative order or full-scope lexicographic string ID; stable existing fusion/reranker order thereafter',
        'timing':'CPU sequential; no query-vector cache; model/corpus setup separate; first_pass after shared setup is not independent cold-process/hardware latency',
        'official_observations':'warm repeat0, one result per case/method; repeats report consistency, not independent observations',
        'errors':'caught per observation as error, retained in denominators; missing collections/count mismatch abort setup before cases',
        'policy_analysis':'mechanical status/presence/false-block checks plus separately recorded semantic content adjudication; no evaluation intervention in retrieval',
        'blind_content_groups':'post-run formatted responses/status/preferences grouped within case, shuffled seed20261215; mapping separate; same-author review is not independent human judgment',
        'policy_gates':{'unsafe_evidence_candidate_cases_max':0,'clarification_required':8,'false_substitute_cases_max':0,'control_false_blocks_max':1},
        'source_tuning_or_paid_agents':False}
    implementation=[base/name for name in ['benchmark.py','prepare.py','run.py']]
    implementation += [ROOT/'tests/test_pf48_evaluation.py',ROOT/'evaluation/heldout30/benchmark.py']
    implementation += sorted((ROOT/'src').rglob('*.py'))
    source_hashes={p.relative_to(ROOT).as_posix():sha256(p) for p in implementation}
    manifest=freeze_bundle(proposal,base/'frozen_v1',{
        'status':'APPROVED_FROZEN_EXECUTION_AUTHORIZED','execution_authorized':True,
        'approval_quote':'Tôi duyệt protocol, 48 cases và nhãn đề xuất. Hãy freeze bộ PF48 rồi chạy so sánh T/M/C trên bản sau sửa, báo kết quả và limitations; giữ nguyên dữ liệu, bộ held-out cũ và các thay đổi hiện có, chưa commit/push.',
        'authority_note':'This authority supersedes preserved historical draft flags. All proposal bytes and labels remain unchanged.',
        'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'client_date':'2026-12-15','timezone':'Asia/Saigon',
        'original_inputs_sha256':original,'runner_and_source_sha256':source_hashes,
        'model_files_sha256':draft['model_files_sha256'],'model_specs':draft['model_revisions'],
        'python':sys.version,'platform':platform.platform(),'executable':sys.executable,
        'pip_freeze':subprocess.check_output([sys.executable,'-m','pip','freeze','--all'],text=True).splitlines(),
        'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'git_status_before_run':subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).splitlines(),
        'run_config':config})
    frozen=base/'frozen_v1'
    for source in implementation:
        target=frozen/'implementation'/source.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        manifest['files_sha256'][target.relative_to(frozen).as_posix()]=sha256(target)
    write_json(frozen/'FREEZE_MANIFEST.json',manifest)
    print(json.dumps({'freeze_manifest_sha256':sha256(frozen/'FREEZE_MANIFEST.json'),
        'frozen_files':len(manifest['files_sha256']),'original_files_verified':len(original),'scheduled_calls':len(schedule)}))


if __name__=='__main__':main()
