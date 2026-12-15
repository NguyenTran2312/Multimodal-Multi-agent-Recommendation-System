"""Verify approved proposal and freeze execution inputs; no retrieval or model loading."""
from __future__ import annotations

import datetime
import json
import platform
import random
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evaluation.heldout30.benchmark import freeze_bundle, sha256, verify_hashes, write_json


def main():
    base = ROOT / 'evaluation/heldout30'
    proposal = base / 'proposal_v1'
    draft = json.loads((proposal / 'manifest_proposed.json').read_text(encoding='utf-8'))
    baseline = json.loads((base / 'pre_run_baseline.json').read_text(encoding='utf-8'))
    verify_hashes(ROOT, baseline)
    verify_hashes(ROOT, draft['baseline_inputs_sha256'])
    verify_hashes(proposal, draft['proposal_files_sha256'])
    cases = json.loads((proposal / 'cases.json').read_text(encoding='utf-8'))['cases']
    judgments = json.loads((proposal / 'qrels_proposed.json').read_text(encoding='utf-8'))['judgments']
    candidates = json.loads((proposal / 'candidate_evidence.json').read_text(encoding='utf-8'))['candidates']
    for candidate in candidates:
        assert sha256(ROOT / candidate['image_path']) == candidate['image_sha256']
    assert len(cases) == 30 and len(judgments) == 420 and len(candidates) == 14
    complete = [c['id'] for c in cases if c['slice'] == 'ranking'
                and all(j['proposed_label'] in {0, 1, 2} for j in judgments if j['case_id'] == c['id'])]
    assert len(complete) == 14
    rng = random.Random(20261214)
    schedule = []
    for phase, repeats in [('first_pass', 1), ('warm', 3)]:
        for repeat in range(repeats):
            for case in cases:
                methods = ['T', 'M', 'C']
                rng.shuffle(methods)
                schedule.extend({'phase': phase, 'repeat': repeat, 'case_id': case['id'], 'method': m} for m in methods)
    config = {
        'methods': {'T': 'MiniLM text', 'M': 'MiniLM text + CLIP text-to-photo',
                    'C': 'MiniLM text + CLIP text-to-existing-clip-text'},
        'candidate_ids': [c['candidate_id'] for c in candidates], 'depth': 14, 'output_k': 3,
        'fusion_weights': [1.0, 1.0], 'seed': 20261214, 'bootstrap_draws': 10000,
        'official_complete_case_ids': complete, 'schedule': schedule,
        'primary_track': 'raw query, empty preferences, production fuse/rerank/dedup',
        'robustness_track': 'unmodified free production parser and graph interrupted after retrieval for T/M/C',
        'scope': 'only 14 dish representatives; other kinds unavailable and logged; routing-caused empty is NOT successful abstention',
        'control_backend': 'exact float32 squared L2 in memory; Chroma metadata get enforces same filters; no upsert',
        'tie_order': 'ascending exact distance then frozen candidate order; existing stable fusion/reranker ties thereafter',
        'timing': 'CPU sequential; no query embedding cache; startup/model load/control-corpus setup separate; first_pass is post-setup first query pass, NOT independent cold-process or cold-hardware latency',
        'no_tuning': True, 'paid_agents_or_web': False,
        'robustness_scoring': 'posthoc outcome taxonomy only, no oracle intervention; generated assertions not assessed',
    }
    model_specs = json.loads((ROOT / 'data/pilot_commons/models.json').read_text(encoding='utf-8'))
    model_files = {}
    for model in model_specs:
        for p in Path(model['path']).rglob('*'):
            if p.is_file():
                model_files[p.relative_to(ROOT).as_posix()] = sha256(p)
    implementation = [base / name for name in ('benchmark.py', 'prepare.py', 'run.py')]
    implementation += [ROOT / 'tests/test_heldout30_benchmark.py']
    source_files = {p.relative_to(ROOT).as_posix(): sha256(p) for p in implementation}
    authority = {
        'status': 'APPROVED_FROZEN_EXECUTION_AUTHORIZED', 'execution_authorized': True,
        'approval_quote': 'Tôi duyệt protocol, 30 cases và nhãn đề xuất. Hãy freeze bộ này rồi chạy so sánh cả ba phương án, báo kết quả và limitations; giữ nguyên dữ liệu, chưa commit/push.',
        'authority_note': 'This manifest supersedes historical draft flags in byte-identical proposal snapshots. No labels changed.',
        'frozen_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'client_date': '2026-12-15', 'timezone': 'Asia/Saigon',
        'original_inputs_sha256': baseline, 'runner_sha256': source_files,
        'model_files_sha256': model_files, 'model_specs': model_specs,
        'git_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'python': sys.version, 'platform': platform.platform(), 'executable': sys.executable,
        'pip_freeze': subprocess.check_output([sys.executable, '-m', 'pip', 'freeze', '--all'], text=True).splitlines(),
        'run_config': config,
    }
    frozen = base / 'frozen_v1'
    manifest = freeze_bundle(proposal, frozen, authority)
    # Include exact runner source snapshots; final manifest hashes cover these additions too.
    for p in implementation:
        dest = frozen / 'implementation' / p.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
        manifest['files_sha256'][dest.relative_to(frozen).as_posix()] = sha256(dest)
    write_json(frozen / 'FREEZE_MANIFEST.json', manifest)
    print(json.dumps({'frozen': str(frozen), 'manifest_sha256': sha256(frozen / 'FREEZE_MANIFEST.json'),
                      'schedule_entries': len(schedule), 'official_cases': complete, 'original_files_verified': len(baseline)}))


if __name__ == '__main__':
    main()
