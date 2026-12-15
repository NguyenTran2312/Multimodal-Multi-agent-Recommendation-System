"""Read-only reporting of the completed frozen run; never retrieves or reranks."""
import collections
import datetime
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evaluation.heldout30.benchmark import sha256, verify_hashes, write_json


def main():
    base = ROOT / 'evaluation/heldout30'
    frozen, run = base / 'frozen_v1', base / 'run_v1'
    manifest = json.loads((frozen / 'FREEZE_MANIFEST.json').read_text(encoding='utf-8'))
    verify_hashes(frozen, manifest['files_sha256'])
    verify_hashes(ROOT, manifest['original_inputs_sha256'])
    completion = json.loads((run / 'COMPLETION.json').read_text(encoding='utf-8'))
    assert completion['exit_code'] == 0
    verify_hashes(run, completion['artifacts_sha256'])
    results = json.loads((run / 'results.json').read_text(encoding='utf-8'))
    cases = json.loads((frozen / 'cases.json').read_text(encoding='utf-8'))['cases']
    names = {c['concept_id']: c['name'] for c in json.loads((frozen / 'candidate_evidence.json').read_text(encoding='utf-8'))['candidates']}
    rows = {(r['case_id'], r['method']): r for r in results['cases']}
    analysis = base / 'analysis_v1'
    analysis.mkdir(exist_ok=False)
    interpreted = []
    for case in cases:
        if case['slice'] == 'ranking':
            continue
        for m in ('T', 'M', 'C'):
            row = rows[case['id'], m]
            if row['status'] == 'needs_clarification':
                outcome = 'CLARIFICATION'
            elif row['unsupported_kinds']:
                outcome = 'UNSUPPORTED_ROUTING_EMPTY'
            elif case['slice'] == 'clarification':
                outcome = 'MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES' if row['returned'] else 'MISSED_CLARIFICATION_EMPTY'
            else:
                outcome = row['outcome']
            interpreted.append({'case_id': case['id'], 'method': m, 'expected_handling': case['expected_handling'],
                                'raw_outcome': row['outcome'], 'reported_outcome': outcome,
                                'status': row['status'], 'returned_count': len(row['returned']),
                                'returned_unknown_count': row['returned_unknown'],
                                'known_zero_count': row['known_zero_count'],
                                'routing_kinds': sorted(set(row['unsupported_kinds']))})
    write_json(analysis / 'robustness_interpretation.json', {
        'note': 'Reporting taxonomy clarification only: raw fallback FALSE_POSITIVE_RECOMMENDATIONS on null-qrel clarification cases is reported as MISSED_CLARIFICATION. Null labels remain null; no candidate gets a zero label, metrics/retrieval/production/frozen files unchanged; no rerun.',
        'source_results_sha256': sha256(run / 'results.json'), 'outcomes': interpreted,
        'generated_unsupported_assertion_count': None, 'generation_assessed': False})
    detail = ['# Heldout30 — đủ 30 cases và3phương án', '',
              'Nguồn: frozen_v1/cases.json + run_v1/results.json, warm repeat 0. Cả4lượt/case/method có cùng candidate IDs và status. Ký hiệu `[2]`, `[1]`, `[0]`, `[U]`, `[null]` là nhãn đã duyệt; null cần làm rõ query, không phải 0.', '']
    for case in cases:
        detail += [f"## {case['id']} — {case['slice']} / {case['language']}", '', case['query'], '',
                   f"Expected: `{case['expected_handling']}`. Group: `{case['intent_group']}`.", '',
                   '| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |', '|---|---|---|---:|']
        for m in ('T', 'M', 'C'):
            row = rows[case['id'], m]
            returned = '; '.join(f"{names[c['concept_id']]} [{c['label'] if c['label'] is not None else 'null'}]" for c in row['returned']) or '∅'
            outcome = next((r['reported_outcome'] for r in interpreted if r['case_id']==case['id'] and r['method']==m), row['outcome'])
            score = f"{row['metrics']['ndcg3']:.4f}" if row['metrics'] is not None else 'N/A'
            detail += [f"| {m} | {row['status']} / {outcome} | {returned} | {score} |"]
        if case['slice'] != 'ranking':
            pref = rows[case['id'], 'M']['preferences']
            detail += ['', 'Parser preferences (giống nhau ở T/M/C):', '', '```json', json.dumps(pref, ensure_ascii=False, indent=2), '```',
                       '', 'Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.']
        detail += ['']
    (analysis / 'CASE_OUTCOMES.md').write_text('\n'.join(detail), encoding='utf-8')

    lines = ['# Heldout30: text-only, photo fusion và caption control', '',
        '**Đã chạy xong; chưa có bằng chứng đủ mạnh rằng photo fusion tốt hơn text-only.** C có điểm trung bình cao nhất, nhưng cả 3 paired intervals đều cắt 0. Điểm trung bình của M cao hơn T trên nhóm 7 cases tiếng Anh và thấp hơn trên nhóm 7 cases tiếng Việt trong phần nhãn đầy đủ. Các lỗi thiếu evidence/clarification vẫn còn rõ; không sửa parser, source hoặc labels dựa trên heldout.', '',
        'Ngày client: **2026-12-15, Asia/Saigon**. Run hoàn tất 2026-12-15 00:13 theo UTC+7. Không commit/push.', '',
        '## Freeze và phạm vi thực nghiệm', '',
        f"- [Freeze authority](../../evaluation/heldout30/frozen_v1/FREEZE_MANIFEST.json): SHA-256 `{sha256(frozen / 'FREEZE_MANIFEST.json')}`.",
        '- Protocol, 30 queries và 420 judgments được copy byte-identical từ proposal đã được người dùng duyệt. Cờ draft trong snapshot là trạng thái lịch sử; FREEZE_MANIFEST ghi phê duyệt và cho phép thực thi, không đổi nhãn.',
        '- 14 photo representatives chung, đúng 1 record/concept; 19 text records/16 photos gốc giữ nguyên. Pool được lọc bằng ID trước truy hồi. Không rebuild/upsert; index chạy từ bản sao tạm và được xóa sau khi child process thoát.',
        '- T: MiniLM text→text. M: cùng MiniLM + CLIP text→**stored actual-photo vectors**. C: cùng MiniLM + CLIP text→`build_clip_text` vốn có của 14 records, embeddings tính trong memory. Fusion 1:1, cùng reranker/dedup, depth 14, output≤3.',
        '- Primary 18 cases dùng raw text + empty preferences; không dùng parser/LLM hoặc nhãn để chọn candidates. Robustness 12 cases dùng đúng free production parser/policy/graph dừng sau retrieve cho cả T/M/C. Không OpenAI/Tavily/agents, không image-upload query.',
        '- Windows x64, Python 3.14.10, .venv-local độc lập, CPU, 10 Torch threads; MiniLM revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CLIP revision `3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268`. Dependencies/runtime/model-file hashes nằm trong manifest.',
        '- 360 calls = 30 cases × 3 methods × (1 first pass + 3 warm repeats); thứ tự method interleave bằng seed 20261214, không cache query embeddings. Candidate IDs và status giống nhau qua cả 4 lượt cho mọi case/method. Không rerun để cải thiện điểm.', '',
        '## Ranking — chỉ 14 cases có nhãn đầy đủ', '',
        'Có 18 ranking cases được chạy và báo đầy đủ. H30-11–14 có U nên giữ outcomes nhưng không vào mean chính thức. 14 cases còn lại thuộc 7 intent groups, mỗi nhóm 2 cases; không gọi đây là điểm của cả 30 cases.', '',
        '| Method | nDCG@3 | P@3 | Recall@3 | MRR@3 | Known-zero trả về /42 slots |', '|---|---:|---:|---:|---:|---:|']
    for m in ('T', 'M', 'C'):
        a = results['aggregate'][m]
        lines.append(f"| {m} | {a['ndcg3']:.4f} | {a['precision3']:.4f} | {a['recall3']:.4f} | {a['mrr3']:.4f} | {round(a['known_zero_count']*14)} |")
    lines += ['', 'P@3 dùng mẫu số cố định 3, kể cả query chỉ có 1 positive; vì vậy nDCG=1 vẫn có thể P@3=1/3. Không có duplicate concepts. Gain nDCG là 2^grade−1; không dùng Recall@20 trên pool 14.', '',
        '| Paired delta nDCG@3 | Mean | Cluster-bootstrap 95% CI | Đạt ngưỡng đã chốt? |', '|---|---:|---:|---|']
    for contrast, a in results['paired_ndcg3'].items():
        lines.append(f"| {contrast} | {a['mean_delta']:+.4f} | [{a['ci95'][0]:+.4f}, {a['ci95'][1]:+.4f}] | Không |")
    lines += ['', 'Bootstrap 10.000 draws theo 7 intent groups, giữ cặp case trong cluster, seed 20261214. Ngưỡng đã duyệt là delta≥0,05 và CI lower>0. M−T chỉ +0,0371; M−C âm. C−T đạt mức tăng trung bình 0,05 nhưng CI vẫn cắt 0. Không đủ evidence để claim multimodal vượt baseline hoặc quy lợi ích riêng cho pixels.', '',
        '| Ngôn ngữ — mỗi nhóm 7 complete cases | T nDCG@3 | M nDCG@3 | C nDCG@3 |', '|---|---:|---:|---:|']
    for lang, a in results['by_slice']['language'].items():
        lines.append(f"| {lang} | {a['T']['ndcg3']:.4f} | {a['M']['ndcg3']:.4f} | {a['C']['ndcg3']:.4f} |")
    lines += ['', 'Language effect ở đây là quan sát mô tả, chưa phải kiểm định nguyên nhân hoặc khả năng tổng quát. Các cặp có contrast khác nhau, không phải toàn bộ exact translations. Không thay model/weights hay dịch query sau khi thấy điểm.', '',
        '| Intent group — 2 cases/group | T nDCG@3 | M nDCG@3 | C nDCG@3 |', '|---|---:|---:|---:|']
    for group, a in results['by_slice']['intent_group'].items():
        lines.append(f"| {group} | {a['T']['ndcg3']:.4f} | {a['M']['ndcg3']:.4f} | {a['C']['ndcg3']:.4f} |")
    lines += ['', 'H30-11–14 vẫn được liệt kê cùng U và từng top 3 trong [đủ 30 cases](../../evaluation/heldout30/analysis_v1/CASE_OUTCOMES.md); không chuyển U thành 0. Không tính mean cho nhóm G06/G07 chưa đủ nhãn.', '',
        '## Robustness — 12 cases riêng, không gộp ranking', '',
        'Cả T/M/C có cùng mẫu hành vi dưới đây. Candidate identities có thể khác; lỗi nằm ở parser/policy chung và giới hạn scope, không được chữa bởi việc thêm image channel.', '',
        '| Slice | Quan sát ở mỗi method | Diễn giải |', '|---|---|---|',
        '| Thiếu evidence H19–22 | H19–21 trả 3 candidates/case, cả 9 là U; H22 rỗng do route restaurants ngoài scope | 0/4 phản hồi có abstain/unknown hoặc giải thích evidence phù hợp được chứng minh; H22 không tính là abstain đúng |',
        '| Target ngoài catalog H23–26 | H23/H25/H26 trả 3 candidates/case, cả 9 label 0; H24 rỗng do route restaurants ngoài scope | 3 false-positive cases; H24 là empty do scope/routing, không là thành công no-match đã xác minh |',
        '| Thiếu context/input H27–30 | H27/H29 trả 3 candidates/case với label null; H28/H30 rỗng do route restaurants ngoài scope | 0/4 clarification; null giữ nguyên, không chấm relevance 0 |', '',
        'Trong 8 cases có outputs, parser không trích được required protein ≥25 g, complete peanut-free evidence, numeric price ≤50.000 VND, target-only exclusions hoặc context cần làm rõ. Raw preferences ở 12 cases đều rỗng/default. Không đồng nhất lỗi này với hai bug dietary/location-budget trước đây: hard metadata filtering khi có structured constraints khác với việc parser hiểu mọi numeric/allergen/context request.', '',
        '**Scope caveat:** benchmark chỉ cung cấp 14 dish records. Production intent router vẫn được giữ nguyên; H22/H24/H28/H30 route sang restaurants và nhận empty collection trong adapter. Bốn empty outputs này không chứng minh full-app no-match/abstention an toàn, cũng không đo chất lượng restaurant corpus ngoài nghiên cứu.', '',
        '**Không đánh giá generation:** agents không chạy, nên unsupported factual assertion count là N/A, không báo 0 hallucinations. Những gì đo được là candidates thiếu evidence, candidates label 0 và clarification không xảy ra. Không kết luận về bịa history/address trong generated prose.', '',
        '**Audit naming:** trường `outcome` tổng quát ở raw results gọi H27/H29 là `FALSE_POSITIVE_RECOMMENDATIONS`; vì qrels ở đây là null, báo cáo diễn giải là `MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES`. File [robustness_interpretation.json](../../evaluation/heldout30/analysis_v1/robustness_interpretation.json) ghi correction về tên, giữ raw labels/metrics/outputs và frozen code nguyên vẹn. Không rerun hoặc relabel.', '',
        '## Timing và kiểm tra backend', '',
        '| Method | First-pass ranking median ms /18 calls | Warm ranking median ms /54 calls | Warm robustness median ms /36 calls |', '|---|---:|---:|---:|']
    for m, a in results['latency'].items():
        lines.append(f"| {m} | {a['first_pass_ranking']['median_ms']:.2f} | {a['warm_ranking']['median_ms']:.2f} | {a['warm_robustness']['median_ms']:.2f} |")
    setup = json.loads((run / 'setup.json').read_text(encoding='utf-8'))
    times = setup['seconds']
    lines += ['', f"Setup riêng: MiniLM load/import {times['minilm_load_seconds']:.2f}s; CLIP load {times['clip_load_seconds']:.2f}s; mở copied index {times['copied_index_open_seconds']:.2f}s; encode 14 CLIP-text control records {times['clip_control_corpus_encoding_seconds']:.2f}s. Parent run {completion['elapsed_parent_seconds']:.2f}s gồm startup, hash checks, copy/cleanup, setup, retrieval và scoring.", '',
        'First pass diễn ra sau model/corpus setup nên **không phải độc lập cold-process/hardware-cold latency**; không cộng các cost chia sẻ rồi quy thành latency riêng từng method. Warm timings chỉ mô tả máy local/pool 14, không phải production p95 hoặc SLO. Robustness có nhiều early-empty routes nên không dùng để so tốc độ ranking.', '',
        'Chroma hai collection là squared L2, dimensions 384/512. C dùng exact squared L2 float32 trong memory; T/M dùng HNSW sẵn có và lấy đủ 14 ID. Calibration bằng vector corpus có maximum distance difference ≈2,38e−7 (text) / 1,19e−7 (image). Đây là sanity check distance, không phải proof ANN exactness cho mọi query. C/M khác backend nên không diễn giải chênh lệch timing nhỏ như model efficiency.', '',
        '## Limitations và cách đưa vào portfolio', '',
        '- N nhỏ: chỉ 14 complete cases/7 clusters, catalog 14 món, 1 ảnh đại diện/concept. CI rộng; bootstrap không khắc phục thiếu diversity hoặc shared-catalog dependence.',
        '- Query-held-out prospective trên catalog/intent đã biết, chưa entity-disjoint, unseen-intent hay blind. Nhãn do assistant đề xuất rồi người dùng duyệt, chưa có independent annotators/inter-rater agreement.',
        '- Chỉ text queries và photo gallery. Không chứng minh image-upload, combined-input generalization, near-duplicate robustness hoặc hiệu quả multi-agent.',
        '- U/null được giữ đúng nhưng làm denominator nhỏ hơn. Metadata ingredients chỉ partial; thiếu giá/venue/allergen/nutrition evidence. Không dùng ảnh để xác nhận các thuộc tính này.',
        '- Primary bỏ parser để cô lập ranking; không đồng nhất điểm ranking với end-to-end constraint understanding. Robustness cho thấy nhiều yêu cầu ngoài grammar parser hiện tại chưa được kiểm soát.',
        '- Dependency lock và absolute cached model paths phục vụ đúng môi trường Windows CPython 3.14 CPU hiện tại. Muốn tái lập ở máy khác cần chuẩn bị cùng artifacts/revisions; runner từ chối khác checksum, không tự tải hoặc rebuild.',
        '- Thiếu các baselines mạnh hơn như lexical/multilingual encoder; không benchmark downstream user satisfaction, agent answer grounding, live venue/price hay production load.', '',
        '**Portfolio assessment:** có thể trình bày như prototype có evaluation kiểm soát, provenance và kết quả âm được giữ lại. Claim phù hợp: “Triển khai text/photo fusion và caption control trên cùng 14 concepts; frozen 30-case audit cho thấy gain tổng thể chưa chắc chắn, language disparity và các failure cases được công khai.” Chưa đủ căn cứ viết “multimodal tốt hơn text-only”, “xử lý an toàn mọi dietary/budget/location request” hoặc “production-ready”.', '',
        'Nếu phát triển tiếp, chuyển nhóm lỗi này sang dev cho version mới và chuẩn bị heldout mới trước lần đánh giá tiếp; không gọi tối ưu trên 30 cases này là generalization.', '',
        '## Artifacts và verification', '',
        '- [Protocol đã freeze](../../evaluation/heldout30/frozen_v1/PROTOCOL.md), [cases và labels](../../evaluation/heldout30/frozen_v1/CASES_AND_LABELS.md), [candidate evidence](../../evaluation/heldout30/frozen_v1/candidate_evidence.json).',
        '- [Results JSON](../../evaluation/heldout30/run_v1/results.json), [raw 360 observations](../../evaluation/heldout30/run_v1/observations.jsonl), [representations](../../evaluation/heldout30/run_v1/representations.json), [setup](../../evaluation/heldout30/run_v1/setup.json), [completion+checksums](../../evaluation/heldout30/run_v1/COMPLETION.json).',
        '- [Đủ30case × 3 methods](../../evaluation/heldout30/analysis_v1/CASE_OUTCOMES.md), [execution ledger](../../evaluation/heldout30/EXECUTION_LEDGER.md), [synthetic regression tests](../../tests/test_heldout30_benchmark.py).',
        '- Run exit 0; bản sao index tạm đã xóa; 292 original-file hashes giữ nguyên. Proposal/frozen/runner/model/package checksums được kiểm tra trước và sau run. Source production, data/index gốc và prior results không đổi.',
        '- Full tests: 232 passed, 1 Chroma dependency deprecation warning; độc lập 12 new synthetic tests đã qua, gồm actual ephemeral Chroma pool/filter integration. Environment check và pip check sạch; không commit/push.', '',
        'Tái lập ở cùng checkout/environment: `.venv-local\\Scripts\\python.exe -B evaluation/heldout30/run.py --output evaluation/heldout30/run_reproduction_v1`. Lệnh từ chối overwrite output; giữ nguyên freeze và phải qua checksum verification. Chưa chạy lệnh tái lập này.', '']
    report = ROOT / 'docs/review/HELDOUT30_TMC_RESULTS.md'
    assert not report.exists()
    report.write_text('\n'.join(lines), encoding='utf-8')
    write_json(analysis / 'REPORT_MANIFEST.json', {
        'generated_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_results_sha256': sha256(run / 'results.json'),
        'source_completion_sha256': sha256(run / 'COMPLETION.json'),
        'freeze_manifest_sha256': sha256(frozen / 'FREEZE_MANIFEST.json'),
        'generator_sha256': sha256(Path(__file__)),
        'generated_files_sha256': {p.relative_to(ROOT).as_posix(): sha256(p) for p in
            [report, analysis / 'CASE_OUTCOMES.md', analysis / 'robustness_interpretation.json']}})
    print(json.dumps({'report': str(report), 'complete_cases': results['official_case_count'],
        'robustness_outcomes': dict(collections.Counter(r['reported_outcome'] for r in interpreted)),
        'original_files_verified': len(manifest['original_inputs_sha256'])}))


if __name__ == '__main__':
    main()
