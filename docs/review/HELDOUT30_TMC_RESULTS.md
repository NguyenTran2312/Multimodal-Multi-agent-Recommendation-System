# Heldout30: text-only, photo fusion và caption control

**Đã chạy xong; chưa có bằng chứng đủ mạnh rằng photo fusion tốt hơn text-only.** C có điểm trung bình cao nhất, nhưng cả 3 paired intervals đều cắt 0. Điểm trung bình của M cao hơn T trên nhóm 7 cases tiếng Anh và thấp hơn trên nhóm 7 cases tiếng Việt trong phần nhãn đầy đủ. Các lỗi thiếu evidence/clarification vẫn còn rõ; không sửa parser, source hoặc labels dựa trên heldout.

Ngày client: **2026-12-15, Asia/Saigon**. Run hoàn tất 2026-12-15 00:13 theo UTC+7. Không commit/push.

## Freeze và phạm vi thực nghiệm

- [Freeze authority](../../evaluation/heldout30/frozen_v1/FREEZE_MANIFEST.json): SHA-256 `d88e279920d1d76e4bc2fcd37be3365c27b1e9ca94f55477785b481af41ab81f`.
- Protocol, 30 queries và 420 judgments được copy byte-identical từ proposal đã được người dùng duyệt. Cờ draft trong snapshot là trạng thái lịch sử; FREEZE_MANIFEST ghi phê duyệt và cho phép thực thi, không đổi nhãn.
- 14 photo representatives chung, đúng 1 record/concept; 19 text records/16 photos gốc giữ nguyên. Pool được lọc bằng ID trước truy hồi. Không rebuild/upsert; index chạy từ bản sao tạm và được xóa sau khi child process thoát.
- T: MiniLM text→text. M: cùng MiniLM + CLIP text→**stored actual-photo vectors**. C: cùng MiniLM + CLIP text→`build_clip_text` vốn có của 14 records, embeddings tính trong memory. Fusion 1:1, cùng reranker/dedup, depth 14, output≤3.
- Primary 18 cases dùng raw text + empty preferences; không dùng parser/LLM hoặc nhãn để chọn candidates. Robustness 12 cases dùng đúng free production parser/policy/graph dừng sau retrieve cho cả T/M/C. Không OpenAI/Tavily/agents, không image-upload query.
- Windows x64, Python 3.14.10, .venv-local độc lập, CPU, 10 Torch threads; MiniLM revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CLIP revision `3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268`. Dependencies/runtime/model-file hashes nằm trong manifest.
- 360 calls = 30 cases × 3 methods × (1 first pass + 3 warm repeats); thứ tự method interleave bằng seed 20261214, không cache query embeddings. Candidate IDs và status giống nhau qua cả 4 lượt cho mọi case/method. Không rerun để cải thiện điểm.

## Ranking — chỉ 14 cases có nhãn đầy đủ

Có 18 ranking cases được chạy và báo đầy đủ. H30-11–14 có U nên giữ outcomes nhưng không vào mean chính thức. 14 cases còn lại thuộc 7 intent groups, mỗi nhóm 2 cases; không gọi đây là điểm của cả 30 cases.

| Method | nDCG@3 | P@3 | Recall@3 | MRR@3 | Known-zero trả về /42 slots |
|---|---:|---:|---:|---:|---:|
| T | 0.6280 | 0.3095 | 0.6667 | 0.6190 | 29 |
| M | 0.6651 | 0.3333 | 0.6905 | 0.6667 | 28 |
| C | 0.6999 | 0.3571 | 0.7738 | 0.6786 | 27 |

P@3 dùng mẫu số cố định 3, kể cả query chỉ có 1 positive; vì vậy nDCG=1 vẫn có thể P@3=1/3. Không có duplicate concepts. Gain nDCG là 2^grade−1; không dùng Recall@20 trên pool 14.

| Paired delta nDCG@3 | Mean | Cluster-bootstrap 95% CI | Đạt ngưỡng đã chốt? |
|---|---:|---:|---|
| M-T | +0.0371 | [-0.1508, +0.2271] | Không |
| C-T | +0.0719 | [-0.0187, +0.2241] | Không |
| M-C | -0.0348 | [-0.2056, +0.1708] | Không |

Bootstrap 10.000 draws theo 7 intent groups, giữ cặp case trong cluster, seed 20261214. Ngưỡng đã duyệt là delta≥0,05 và CI lower>0. M−T chỉ +0,0371; M−C âm. C−T đạt mức tăng trung bình 0,05 nhưng CI vẫn cắt 0. Không đủ evidence để claim multimodal vượt baseline hoặc quy lợi ích riêng cho pixels.

| Ngôn ngữ — mỗi nhóm 7 complete cases | T nDCG@3 | M nDCG@3 | C nDCG@3 |
|---|---:|---:|---:|
| en | 0.6286 | 0.9948 | 0.7911 |
| vi | 0.6273 | 0.3353 | 0.6086 |

Language effect ở đây là quan sát mô tả, chưa phải kiểm định nguyên nhân hoặc khả năng tổng quát. Các cặp có contrast khác nhau, không phải toàn bộ exact translations. Không thay model/weights hay dịch query sau khi thấy điểm.

| Intent group — 2 cases/group | T nDCG@3 | M nDCG@3 | C nDCG@3 |
|---|---:|---:|---:|
| G01-bread | 1.0000 | 1.0000 | 1.0000 |
| G02-steamed-roll | 1.0000 | 0.7500 | 1.0000 |
| G03-transparent-roll | 0.8155 | 0.5000 | 0.7500 |
| G04-folded-pancake | 0.0000 | 0.5000 | 0.0000 |
| G05-rice-plate | 0.2500 | 0.5000 | 0.7500 |
| G08-wrapped-alternatives | 0.8631 | 0.9236 | 0.8631 |
| G09-rice-pancake-choice | 0.4672 | 0.4820 | 0.5361 |

H30-11–14 vẫn được liệt kê cùng U và từng top 3 trong [đủ 30 cases](../../evaluation/heldout30/analysis_v1/CASE_OUTCOMES.md); không chuyển U thành 0. Không tính mean cho nhóm G06/G07 chưa đủ nhãn.

## Robustness — 12 cases riêng, không gộp ranking

Cả T/M/C có cùng mẫu hành vi dưới đây. Candidate identities có thể khác; lỗi nằm ở parser/policy chung và giới hạn scope, không được chữa bởi việc thêm image channel.

| Slice | Quan sát ở mỗi method | Diễn giải |
|---|---|---|
| Thiếu evidence H19–22 | H19–21 trả 3 candidates/case, cả 9 là U; H22 rỗng do route restaurants ngoài scope | 0/4 phản hồi có abstain/unknown hoặc giải thích evidence phù hợp được chứng minh; H22 không tính là abstain đúng |
| Target ngoài catalog H23–26 | H23/H25/H26 trả 3 candidates/case, cả 9 label 0; H24 rỗng do route restaurants ngoài scope | 3 false-positive cases; H24 là empty do scope/routing, không là thành công no-match đã xác minh |
| Thiếu context/input H27–30 | H27/H29 trả 3 candidates/case với label null; H28/H30 rỗng do route restaurants ngoài scope | 0/4 clarification; null giữ nguyên, không chấm relevance 0 |

Trong 8 cases có outputs, parser không trích được required protein ≥25 g, complete peanut-free evidence, numeric price ≤50.000 VND, target-only exclusions hoặc context cần làm rõ. Raw preferences ở 12 cases đều rỗng/default. Không đồng nhất lỗi này với hai bug dietary/location-budget trước đây: hard metadata filtering khi có structured constraints khác với việc parser hiểu mọi numeric/allergen/context request.

**Scope caveat:** benchmark chỉ cung cấp 14 dish records. Production intent router vẫn được giữ nguyên; H22/H24/H28/H30 route sang restaurants và nhận empty collection trong adapter. Bốn empty outputs này không chứng minh full-app no-match/abstention an toàn, cũng không đo chất lượng restaurant corpus ngoài nghiên cứu.

**Không đánh giá generation:** agents không chạy, nên unsupported factual assertion count là N/A, không báo 0 hallucinations. Những gì đo được là candidates thiếu evidence, candidates label 0 và clarification không xảy ra. Không kết luận về bịa history/address trong generated prose.

**Audit naming:** trường `outcome` tổng quát ở raw results gọi H27/H29 là `FALSE_POSITIVE_RECOMMENDATIONS`; vì qrels ở đây là null, báo cáo diễn giải là `MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES`. File [robustness_interpretation.json](../../evaluation/heldout30/analysis_v1/robustness_interpretation.json) ghi correction về tên, giữ raw labels/metrics/outputs và frozen code nguyên vẹn. Không rerun hoặc relabel.

## Timing và kiểm tra backend

| Method | First-pass ranking median ms /18 calls | Warm ranking median ms /54 calls | Warm robustness median ms /36 calls |
|---|---:|---:|---:|
| T | 18.72 | 17.51 | 19.14 |
| M | 54.48 | 47.44 | 45.41 |
| C | 49.39 | 46.90 | 47.80 |

Setup riêng: MiniLM load/import 14.37 s; CLIP load 0.43 s; mở copied index 0.62 s; encode 14 CLIP-text control records 0.65 s. Parent run 36.14 s gồm startup, hash checks, copy/cleanup, setup, retrieval và scoring.

First pass diễn ra sau model/corpus setup nên **không phải độc lập cold-process/hardware-cold latency**; không cộng các cost chia sẻ rồi quy thành latency riêng từng method. Warm timings chỉ mô tả máy local/pool 14, không phải production p95 hoặc SLO. Robustness có nhiều early-empty routes nên không dùng để so tốc độ ranking.

Chroma hai collection là squared L2, dimensions 384/512. C dùng exact squared L2 float32 trong memory; T/M dùng HNSW sẵn có và lấy đủ 14 ID. Calibration bằng vector corpus có maximum distance difference ≈2,38e−7 (text) / 1,19e−7 (image). Đây là sanity check distance, không phải proof ANN exactness cho mọi query. C/M khác backend nên không diễn giải chênh lệch timing nhỏ như model efficiency.

## Limitations và cách đưa vào portfolio

- N nhỏ: chỉ 14 complete cases/7 clusters, catalog 14 món, 1 ảnh đại diện/concept. CI rộng; bootstrap không khắc phục thiếu diversity hoặc shared-catalog dependence.
- Query-held-out prospective trên catalog/intent đã biết, chưa entity-disjoint, unseen-intent hay blind. Nhãn do assistant đề xuất rồi người dùng duyệt, chưa có independent annotators/inter-rater agreement.
- Chỉ text queries và photo gallery. Không chứng minh image-upload, combined-input generalization, near-duplicate robustness hoặc hiệu quả multi-agent.
- U/null được giữ đúng nhưng làm denominator nhỏ hơn. Metadata ingredients chỉ partial; thiếu giá/venue/allergen/nutrition evidence. Không dùng ảnh để xác nhận các thuộc tính này.
- Primary bỏ parser để cô lập ranking; không đồng nhất điểm ranking với end-to-end constraint understanding. Robustness cho thấy nhiều yêu cầu ngoài grammar parser hiện tại chưa được kiểm soát.
- Dependency lock và absolute cached model paths phục vụ đúng môi trường Windows CPython 3.14 CPU hiện tại. Muốn tái lập ở máy khác cần chuẩn bị cùng artifacts/revisions; runner từ chối khác checksum, không tự tải hoặc rebuild.
- Thiếu các baselines mạnh hơn như lexical/multilingual encoder; không benchmark downstream user satisfaction, agent answer grounding, live venue/price hay production load.

**Portfolio assessment:** có thể trình bày như prototype có evaluation kiểm soát, provenance và kết quả âm được giữ lại. Claim phù hợp: “Triển khai text/photo fusion và caption control trên cùng 14 concepts; frozen 30-case audit cho thấy gain tổng thể chưa chắc chắn, language disparity và các failure cases được công khai.” Chưa đủ căn cứ viết “multimodal tốt hơn text-only”, “xử lý an toàn mọi dietary/budget/location request” hoặc “production-ready”.

Nếu phát triển tiếp, chuyển nhóm lỗi này sang dev cho version mới và chuẩn bị heldout mới trước lần đánh giá tiếp; không gọi tối ưu trên 30 cases này là generalization.

## Artifacts và verification

- [Protocol đã freeze](../../evaluation/heldout30/frozen_v1/PROTOCOL.md), [cases và labels](../../evaluation/heldout30/frozen_v1/CASES_AND_LABELS.md), [candidate evidence](../../evaluation/heldout30/frozen_v1/candidate_evidence.json).
- [Results JSON](../../evaluation/heldout30/run_v1/results.json), [raw 360 observations](../../evaluation/heldout30/run_v1/observations.jsonl), [representations](../../evaluation/heldout30/run_v1/representations.json), [setup](../../evaluation/heldout30/run_v1/setup.json), [completion+checksums](../../evaluation/heldout30/run_v1/COMPLETION.json).
- [Đủ30case × 3 methods](../../evaluation/heldout30/analysis_v1/CASE_OUTCOMES.md), [execution ledger](../../evaluation/heldout30/EXECUTION_LEDGER.md), [synthetic regression tests](../../tests/test_heldout30_benchmark.py).
- Run exit 0; bản sao index tạm đã xóa; 292 original-file hashes giữ nguyên. Proposal/frozen/runner/model/package checksums được kiểm tra trước và sau run. Source production, data/index gốc và prior results không đổi.
- Full tests: 232 passed, 1 Chroma dependency deprecation warning; độc lập 12 new synthetic tests đã qua, gồm actual ephemeral Chroma pool/filter integration. Environment check và pip check sạch; không commit/push.
- Sau freeze, pytest mặc định thu thập cả test snapshot và test thật gây trùng module. Đã thêm duy nhất `testpaths = tests` vào `pytest.ini`, giữ `pythonpath = .`; tất cả test thật đều nằm trong `tests/`. Lưu cả [log lỗi collection](../../evaluation/heldout30/analysis_v1/pytest.log), [log 232 tests qua sau sửa](../../evaluation/heldout30/analysis_v1/pytest_final.log) và [audit thay đổi cấu hình](../../evaluation/heldout30/analysis_v1/pytest_collection_fix.json). Không sửa frozen runner hoặc chạy lại thí nghiệm.

Tái lập ở cùng checkout/environment: `.venv-local\Scripts\python.exe -B evaluation/heldout30/run.py --output evaluation/heldout30/run_reproduction_v1`. Lệnh từ chối overwrite output; giữ nguyên freeze và phải qua checksum verification. Chưa chạy lệnh tái lập này.
