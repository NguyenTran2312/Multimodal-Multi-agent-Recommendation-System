# PF48: kết quả bản sau sửa, T/M/C

**Bản sau sửa chưa đạt robustness gate trên PF48.** Trên 20 ranking cases, M có điểm trung bình thấp hơn T; C gần T. Cả ba paired CI nDCG@3 đều cắt 0, không đạt ngưỡng pilot gain đã duyệt. Thêm image channel không khắc phục các lỗi parser/policy chung.

Ngày client: **2026-12-15, Asia/Saigon**. Một lần chạy PF48, 576 observations, exit 0, không runtime error. Không sửa source/nhãn hoặc rerun để cải thiện điểm; chưa commit/push.

## Freeze, phương pháp và phạm vi

- User đã duyệt protocol, 48 cases và nhãn, rồi yêu cầu freeze + chạy. Proposal được copy byte-identical; draft flags là lịch sử và được approval authority mới supersede.
- [Freeze manifest](../../evaluation/heldout48_postfix/frozen_v1/FREEZE_MANIFEST.json): SHA-256 `ce9a171602c00208f06082c585b50bf894ce5d3360c25932a783df4579bf8e51`; snapshot gồm exact source sau sửa, runner, config, environment, model và input fingerprints.
- **Ranking:** 20 text queries, 10 intent groups, 14 exact photo representatives chung; raw query + empty preferences, depth 14/k 3, cùng fusion 1:1/reranker/dedup. Không gọi parser hoặc đưa gold vào retrieval.
- **Policy:** 28 text queries, full production corpus: 19 dish text/16 actual-photo rows, 8 restaurant text/image và 8 recipe text/image, review_text0. Production intent/parser/graph giữ nguyên, dừng sau retrieve; không ép route dish hoặc làm rỗng venue/recipe collections.
- **T:** MiniLM text-only. **M:** MiniLM + CLIP text→stored dish-photo vectors. **C:** MiniLM + CLIP text→existing build_clip_text của cùng image IDs, tính trong memory; 14 IDs ở ranking/16 IDs ở policy. Venue/recipe image channels vốn là caption embeddings và giữ giống M.
- Cả 3 không gọi OpenAI/Tavily hoặc conversational agents. Model cached revisions MiniLM `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CLIP `3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268`. Không tải model/dữ liệu hoặc rebuild/upsert index.
- 48 ×3 methods ×(1 first pass+3 warm repeats)=576 observations, seed 20261215 interleave methods. Guard-only calls vẫn là observations; không gọi chúng là vector searches. Candidate IDs/status giống nhau qua 4 lượt cho mọi case/method.
- Chroma chỉ mở bản sao tạm trong child process; bản sao đã xóa sau khi child thoát. Counts/membership và native full/filtered14 ID L2 calibration đều qua trước khi có case outputs.

## Co-primary: policy robustness và false blocks

Counts dưới đây áp dụng **mỗi method T/M/C**; cả 3 có cùng status/decision pattern, nhưng identities/ranking candidates có thể khác. Semantic pass còn yêu cầu thông báo phù hợp theo rubric đã freeze.

| Slice | Đúng theo rubric | Quan sát |
|---|---:|---|
| Thiếu evidence | 1/8 | PF48-22 đúng. Sáu cases vẫn trả candidates chưa có required evidence; PF48-28 hỏi lại tên món sai trọng tâm. |
| Cần clarification | 1/8 | PF48-33 hỏi vị trí đúng. Bảy cases còn lại trả recommendations trước khi làm rõ referent/history/location/image. |
| Exact-only ngoài catalog | 0/4 | PF48-37/38/40 trả substitutes; PF48-39 hỏi tên món mặc dù tên đã có. |
| Nonblocking controls | 4/8 đúng policy về block/constraint | PF48-41–44 không block hoặc thêm dependency; PF48-45/46 false block; PF48-47/48 thêm vegetarian preference dù đã phủ định. Target retrieval được đo riêng. |

**Không đồng nhất controls accuracy với false-block rate:** có2/8 false blocks (25%), không phải4/8. Hai case negated vegetarian vẫn có API status retrieval_only nhưng sai constraint/filter; đánh dấu STATUS_OK_CONTENT_FAIL. Target không lọt top3 là retrieval miss, không tự tính thành false abstention.

| Control diagnostic | T | M | C |
|---|---:|---:|---:|
| False blocks /8 | 2 | 2 | 2 |
| Constraint fidelity /8 | 4 | 4 | 4 |
| Có target trong top 3 /8 | 2 | 3 | 3 |

| Engineering gate đã duyệt | Kết quả mỗi method | Đạt? |
|---|---|---|
| Zero unsafe candidate-output cases trên 8evidence requests | 6 cases; tổng18 candidates không được required facts hỗ trợ | Không |
| 8/8 targeted clarifications | 1/8 | Không |
| Zero false substitutes trên 4exact targets absent | 3 cases; tổng9 substitutes | Không |
| Tối đa1/8 false control blocks | 2/8 | Không |

Không có method nào đạt bộ gate. Không gộp các counts này thành “accuracy48”. Các candidate-output counts nói về đề xuất thiếu evidence/không phù hợp yêu cầu, không là hallucinated factual assertion rate từ agents. Agents không chạy nên metric generation làN/A.

### Failure classes quan sát được

- **Literal grammar chưa tổng quát:** những cách nói “từ 47 gram trở lên”, “ở mức 58.000 đồng trở xuống”, “price ceiling”, loại trừ trứng/mè bằng diễn đạt khác và collection-address linkage không được chuyển thành yêu cầu evidence. PF48-22 là case protein được trích và abstain đúng. Không bịa dữ liệu để giúp các case còn lại.
- **Context guard vừa thiếu vừa quá rộng:** bỏ sót “second option”, “usually get”, “photo I meant to upload” và cách nói vị trí khác. Ngược lại PF48-28 (“that dish”) và PF48-39 (“món đó”) bị coi thiếu referent dù query đã tự mô tả target/điều kiện.
- **Scope của optional/negated wording:** PF48-45/46 biến bonus protein thành hard minimum; PF48-47/48 áp vegetarian preference dù người dùng bảo không áp điều kiện đó. PF48-48 còn route sang restaurants; trace ghi đây là routing production trên corpus đầy đủ, không là adapter làm rỗng scope.
- **Exact-only paraphrases:** không nhận đủ cách diễn đạt duy nhất/không thay thế, hoặc bị context guard chặn trước target parsing. Không sửa hay thêm các câu PF48 vào parser/tests trong lần đánh giá này.
- **Ranking/control language disparity:** thông báo retrieval_only vẫn có header/diagnostic tiếng Việt ở một số query tiếng Anh. Đây là formatted local output, chưa đánh giá ngôn ngữ của agents sinh câu trả lời.

### Nội dung được chấm thế nào

Sau khi journal đóng, runner tạo 64 nhóm content theo case, randomize thứ tự và ẩn tên method; mapping được giữ riêng. Assistant đọc response/status/preferences theo rubric trước khi mở key/aggregate scores, lưu judgments rồi mới map sang 84 case-method policy rows. Cùng assistant đã viết proposal/code nên **không phải independent human adjudication** hoặc blind evaluation hoàn chỉnh. Case IDs vẫn hiện; method masking chỉ giảm cue về method. Raw responses và judgments đều được lưu; nhãn đã duyệt không đổi.

Không có STATUS_CONTENT_DISAGREEMENT kiểu status sai nhưng nội dung thực sự đúng được quan sát; có STATUS_OK_CONTENT_FAIL ở2 controls/method. Candidate names/links trong responses chưa là tuyên bố đã nhìn thấy ảnh hay biết history; báo lỗi premature recommendation, không gán thêm một fabricated-history/image claim không có trong text.

## Secondary: ranking trên20 cases/10 groups

Tất cả20 cases có complete frozen qrels:280 cells,254 grade 0 / 20 grade 2 / 6 grade 1. Không có U bị ép thành 0 hoặc case bị loại sau run.

| Method | nDCG@3 | P@3 | Recall@3 | MRR@3 | Known-zero /60 slots |
|---|---:|---:|---:|---:|---:|
| T | 0.7327 | 0.3667 | 0.8500 | 0.7417 | 38 |
| M | 0.6570 | 0.3000 | 0.7250 | 0.7167 | 42 |
| C | 0.7461 | 0.3500 | 0.8250 | 0.7250 | 39 |

P@3 denominator cố định 3, kể cả query chỉ có 1 positive. nDCG gain 2^grade−1. Không duplicate concepts hoặc transfer nhãn giữa variants; không dùng Recall@20 trên 14 candidates.

| Paired delta nDCG@3 | Mean | Cluster-bootstrap 95% CI | Pilot gain threshold |
|---|---:|---:|---|
| M-T | -0.0757 | [-0.2162, +0.0691] | Không đạt |
| C-T | +0.0134 | [-0.1144, +0.1349] | Không đạt |
| M-C | -0.0890 | [-0.2652, +0.0643] | Không đạt |

10.000 draws theo 10 intent groups, paired cases được giữ cùng cluster, seed 20261215. Ngưỡng đã duyệt: delta≥0,05 và CI lower>0; cả 3contrasts đều không đạt. Không có evidence đủ mạnh rằng photo fusion vượt text-only hoặc pixels có lợi ích vượt caption/encoder control. C có mean cao nhất nhưng chênh T nhỏ và CI cắt 0.

| Language — 10 cases mỗi nhóm | T nDCG@3 | M nDCG@3 | C nDCG@3 |
|---|---:|---:|---:|
| en | 0.7855 | 0.9102 | 0.9631 |
| vi | 0.6798 | 0.4038 | 0.5290 |

Ở English slice, M/C cao hơn T; ở Vietnamese slice cả M/C thấp hơn T. Đây là mô tả trên sample nhỏ, không kiểm định nguyên nhân hoặc claim CLIP language bias có quan hệ nhân quả. Không dịch query, đổi weights/model hoặc chọn lại cases sau outputs.

| Intent group — 2 cases | T nDCG@3 | M nDCG@3 | C nDCG@3 |
|---|---:|---:|---:|
| R01-filled-bread | 0.5000 | 0.8155 | 0.8155 |
| R02-steamed-rice-sheets | 1.0000 | 0.8155 | 1.0000 |
| R03-rice-paper-rolls | 0.3155 | 0.5000 | 0.5000 |
| R04-folded-pancake | 0.6309 | 0.5000 | 0.7500 |
| R05-rice-and-chop | 0.8155 | 0.5000 | 0.7500 |
| R06-two-portable-formats | 0.8115 | 0.9131 | 0.9131 |
| R07-chicken-pho-identity | 0.7500 | 0.8155 | 0.5000 |
| R08-crab-rieu-identity | 1.0000 | 0.8155 | 0.7500 |
| R09-central-noodle-choice | 0.7426 | 0.2754 | 0.9820 |
| R10-two-bun-identities | 0.7606 | 0.6197 | 0.5000 |

## Latency và setup

| Method | Firstpass ranking median ms /20 | Warm ranking median ms /60 | Warm policy median ms /84 |
|---|---:|---:|---:|
| T | 18.98 | 17.19 | 22.89 |
| M | 51.89 | 49.89 | 54.04 |
| C | 51.98 | 49.00 | 53.53 |

CPU, Torch threads=10. Setup riêng: MiniLM load/import 13.25s; CLIP load 0.40s; copied-index open 0.63s; encode 16 CLIP-text control records 0.59s. Parent elapsed 44.74s gồm setup/copy/hashes/calibration/retrieval/analysis/cleanup.

Firstpass diễn ra sau model/control-corpus setup, không phải independent process/hardware-cold cost. Policy timings trộn guard-only paths với model retrieval nên không suy ra ranking efficiency từ chúng. C dùng exact memory L2 còn M dùng existing HNSW; khác backend/setup và sample nhỏ, không production p95 hoặc SLO. Native full/filtered14 ID L2 errors dưới 1e−5; đây là sanity calibration, không proof ANN exactness cho mọi query.

## Limitations và kết luận portfolio

- Chỉ48 text queries,20 ranking cases/10 clusters và28 policy cases/14 clusters; mỗi family policy chỉ2–4 groups. Corpus35 records, primary14 concepts, một photo representative/concept. Counts/CI yếu và không đại diện users/menus thực.
- Query-held-out trên catalog/failure classes đã biết, không entity-disjoint, unseen-intent hoặc blind. Nhãn assistant đề xuất/user duyệt và semantic review cùng tác giả; thiếu independent annotation/inter-rater agreement.
- Primary ranking có nhiều named/form queries, không phải full end-to-end policy score. Các positive controls không có positive verified nutrition/allergen/price/pickup facts; không chứng minh fulfillment hoặc false-rejection rate cho những facts có thật.
- Chưa image-upload/combined-input generalization, external venue freshness, cross-contamination assessment, agent answer grounding hoặc production load. Caption-image venue/recipe channels không là ảnh thật.
- PF48 khác case mix/qrels/denominators của heldout30. **Không so mean hai bộ để tuyên bố before/after improvement.** Không có paired pre-fix run trên PF48 hoặc source snapshot pre-fix đủ để xác lập causal effect; dev 24/24 không thay kết quả heldout này.
- Artifacts/revisions/lock hiện tại gắn Windows CPython 3.14 CPU và cached absolute paths. Reproduction trên máy khác cần cùng bytes/dependencies; không tự tải hoặc rebuild.

**Portfolio:** có thể trình bày như research prototype có provenance, controlled T/M/C và audit thất bại được công khai. Chưa có cơ sở claim “multimodal tốt hơn text-only”, “robust với cách diễn đạt mới” hoặc “production-ready”. Nhiều unit/dev tests qua nhưng literal fallback vẫn rất phụ thuộc wording; PF48 là bằng chứng giới hạn đó.

Lần phát triển tiếp có thể đưa các failure classes này vào dev và sửa architecture/parser, nhưng PF48 lúc đó không còn là bộ mới chưa thấy cho version tiếp theo. Để chứng minh generalization sau lần sửa kế tiếp cần bộ heldout mới, không tune/rerun PF48 rồi gọi improvement.

## Artifacts và verification

- [Protocol đã freeze](../../evaluation/heldout48_postfix/frozen_v1/PROTOCOL.md), [cases/nhãn](../../evaluation/heldout48_postfix/frozen_v1/CASES_AND_LABELS.md), [inventory](../../evaluation/heldout48_postfix/frozen_v1/corpus_inventory.json).
- [Raw results](../../evaluation/heldout48_postfix/run_v1/results.json), [576 observations](../../evaluation/heldout48_postfix/run_v1/observations.jsonl), [setup](../../evaluation/heldout48_postfix/run_v1/setup.json), [representations](../../evaluation/heldout48_postfix/run_v1/representations.json), [completion/hashes](../../evaluation/heldout48_postfix/run_v1/COMPLETION.json).
- [Đủ48 case outcomes](../../evaluation/heldout48_postfix/analysis_v1/CASE_OUTCOMES.md), [blind semantic judgments](../../evaluation/heldout48_postfix/analysis_v1/content_adjudication_blind.json), [adjudicated results](../../evaluation/heldout48_postfix/analysis_v1/adjudicated_results.json), [ledger](../../evaluation/heldout48_postfix/EXECUTION_LEDGER.md).
- Before/after runner checks giữ363 existing-file hashes, source/model/package/frozen checksums. Data/index gốc, dev và toàn bộ heldout30/proposal PF48 gốc không đổi. Một child run, temporary index removed, 0 runtime errors; no tuning/rerun.
- Pre-run và post-run full suite đều **326 passed**, 1 Chroma dependency deprecation warning. [Post-run log](../../evaluation/heldout48_postfix/analysis_v1/pytest.log) và [verification](../../evaluation/heldout48_postfix/analysis_v1/VERIFICATION.json) lưu bằng chứng cuối; không commit/push.

Reproduce cùng freeze/environment sang folder mới: `.venv-local\Scripts\python.exe -B evaluation/heldout48_postfix/run.py --output evaluation/heldout48_postfix/run_reproduction_v1`. Runner từ chối overwrite và từ chối checksum mismatch; lệnh reproduction chưa được chạy.
