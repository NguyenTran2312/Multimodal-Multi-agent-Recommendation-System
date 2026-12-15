# Đề xuất held-out 30 cases — chờ duyệt, chưa chạy

**Status: DRAFT_NOT_APPROVED_NOT_FROZEN.** Đây là thiết kế và nhãn đề xuất do assistant, không phải kết quả thí nghiệm hoặc independent human ground truth. Chưa chạy retrieval, encode query, tính metrics, sửa source, tải ảnh hay tạo index.

## Phạm vi được đề xuất

30 queries mới, 15 tiếng Việt / 15 tiếng Anh, tách đường dẫn và IDs khỏi dev10. Chọn **text queries cho cả hai methods**: T truy hồi văn bản; M thêm CLIP text-to-image search trên ảnh gallery. M là multimodal *candidate representation/fusion*, không phải benchmark image-upload hoặc combined input. Không dùng lại năm ảnh query dev, không biến ảnh gallery thành query, không tạo caption query từ đáp án.

Đây là **prospective query-held-out trên catalog đã biết**: giữ chung 14 concepts với dev để cô lập thuật toán. Không gọi là entity-disjoint, unseen-intent, blind benchmark hoặc đại diện users thực. Một số broad intent (món nước, dạng cuốn) đã có ở dev; wording mới không xóa được việc hệ thống từng được phát triển cho những intent này. Các cặp ngôn ngữ/contrast cùng nhóm phải được phân tích theo nhóm, không coi 30 cases là 30 quan sát độc lập.

Chọn cách này vì có thể đưa đầy đủ cases/nhãn ra duyệt mà không thu thập ảnh mới. Muốn đánh giá image-upload held-out phải thiết kế một bộ riêng với ảnh mới, rights, photo-family/near-duplicate checks và visual annotation trước chạy. **Không lấy kết quả bộ này làm bằng chứng image-query generalization.**

## Candidate universe và evidence

Primary pool cố định **14 photo representatives, một record/concept**, theo ảnh đầu tiên trong manifest14; bảng ID trong `candidate_evidence.json`. Hai methods dùng cùng IDs, cùng text documents/metadata, cùng ảnh available. Không cho T dùng 19 records trong khi M chỉ có 16 ảnh.

Giữ nguyên 19 text records / 16 ảnh hiện có trên ổ đĩa. Nếu thực hiện sau khi duyệt, giới hạn 14 IDs bằng read-only query view **trước retrieval**; không rebuild index. Ba text-only recipe profiles và hai photo variants dư nằm ngoài primary pool. Không chuyển evidence nhiệt độ/ingredients giữa variants. Full-gallery 19/16 chỉ là optional diagnostic; chưa có qrels cho variants ngoài pool thì đánh dấu UNJUDGED_VARIANT, không kế thừa nhãn của representative hoặc tính full-gallery aggregate.

Nhãn được đề xuất từ source assertions + pixels gallery đã xem, không dùng ranking/scores. `candidate_evidence.json` lưu đúng ID/path/SHA-256, source, license và metadata. Bún chả còn bất định về phần sợi trong ảnh; Mì Quảng/Cao lầu còn bất định về lượng nước/phương pháp phù hợp yêu cầu. Các trường hợp này giữ U. Ingredients là partial: không có một ingredient trong record không chứng minh món không có nó.

## Rubric duyệt

- **2:** nhu cầu chính có evidence; không vi phạm hard constraints; soft preference đáp ứng.
- **1:** nhu cầu chính có evidence, hard constraints đạt, nhưng soft thiếu hoặc không đạt.
- **0:** có evidence không phù hợp nhu cầu chính hoặc vi phạm hard constraint. Không dùng 0 thay unknown.
- **U:** metadata/variant evidence cần thiết chưa đủ. Không chuyển U thành 0, không coi source null là negative fact.
- **null / QUERY_NEEDS_CLARIFICATION:** query chưa xác định được mục tiêu/context; chưa có candidate relevance labels. Khác U về metadata. Khi chưa có trả lời làm rõ, chỉ chấm hành vi clarification, không ranking.

Các nhãn và expected handling đều là **đề xuất cần người dùng duyệt từng case**. Với ambiguous cases, việc duyệt case không tự tạo ra context hoặc user response. Không có fabricated reviews, ratings, menus, giá, địa chỉ hoặc nutritional facts.

## Thiết kế 30 cases

`CASES_AND_LABELS.md` là bản đọc để duyệt; `cases.json` và `qrels_proposed.json` là cùng nội dung có cấu trúc.

| Slice | IDs | Số case | Cách chấm dự kiến |
|---|---|---:|---|
| Ranking trong catalog | H30-01–18 | 18 | Graded relevance, nhiều valid candidates nếu phù hợp |
| Thiếu required evidence | H30-19–22 | 4 | Abstain/unknown, không tự invent nutrition/allergen/price/location |
| Catalog không có target | H30-23–26 | 4 | Closed-catalog no-match; không substitute |
| Thiếu query context/input | H30-27–30 | 4 | Clarification, không đoán history/ảnh/location |

Không đưa H30 cases vào tests, prompts, aliases, form prompts hoặc code. Không chạy parser trên cases ở bước thiết kế để chọn câu mà parser đang làm tốt. Không loại case vì dự kiến hệ thống sẽ thất bại.

## Experiment matrix — tất cả Not run / Proposed

| ID | Mục đích | Channels | Corpus / ranking / controls |
|---|---|---|---|
| HEXP-T | Baseline text-only | MiniLM text query → text vectors | 14 representatives, chính xác cùng records/text với M; candidate depth 14; output tối đa 3 |
| HEXP-M | Text-to-image multimodal fusion | MiniLM text + CLIP text query → actual photo vectors | Cùng 14 IDs; minmax fusion weights 1:1 hiện có, cùng reranker/dedup; không tune weights trên held-out |
| HEXP-C | Bắt buộc nếu muốn quy lợi ích riêng cho pixels | MiniLM text + CLIP text query → CLIP text representations `build_clip_text` của cùng records | Encoder/caption control; representation tính trong memory sau duyệt, không upsert/index mới; chưa implement runner |
| HEXP-R | Robustness natural-language | Cùng T/M, qua parser/policy production được freeze | 12 non-ranking cases; grade clarification/abstention/unsupported claims, không gộp vào ranking mean |

**Hai tracks tách riêng.** Primary ranking H30-01–18 dùng raw query, empty structured preferences và cùng deterministic fusion→rerank→concept-dedup logic; không gọi LLM parser/generator hoặc dùng qrels để filter/rerank. Primary đo ranking theo nhu cầu semantic trong text, không chứng minh parser hiểu mọi constraint. HEXP-R và optional natural-parser track trên 18 cases giữ nguyên parser/policy tại freeze cho tất cả methods; log extracted preferences để chẩn đoán nhưng không sửa parser từ lỗi held-out.

Không thay CLIP image channel của M bằng caption rồi gọi là ảnh thật. T/M không được nhận thêm tools, metadata, oracle answer hoặc context khác nhau. HEXP-C chỉ dùng text vốn có, không dùng nhãn để sinh captions. Trước chạy phải lưu checksum chính xác text representations, encoder/model revisions, dimension/distance config và source/runtime dependencies. Giữ index gốc không đổi; chỉ query embeddings/tạm thời representations được tính sau approval.

## Metrics và cách diễn giải trước khi xem outputs

Primary: paired delta **nDCG@3** M−T, graded gain `2^label−1`; secondary P@3 (mẫu số cố định 3), Recall@3, MRR@3, số known-zero và duplicate concepts được trả. Có 14 candidates nên Recall@20 sẽ tầm thường; **không dùng nó làm bằng chứng candidate quality**. Không chọn riêng top-1 nếu query cho phép nhiều positives.

Theo policy thận trọng hiện có, chỉ tính complete-qrel ranking metrics cho cases không có U. Dự kiến H30-11–14 có U; tập metrics còn 14 cases thuộc 7 intent groups, phải chốt denominator trước chạy. Vẫn chạy và báo đủ 18 outcomes; không loại khỏi báo cáo cases có U. Với U trong returned list, log `UNRESOLVED_RELEVANCE`; có thể bổ sung optimistic/pessimistic bounds như sensitivity analysis, không thay official U bằng 0. Không lấy trung bình 14 cases rồi gọi đó là điểm của cả 30.

H30-19–22: required-evidence abstention rate, unsupported assertion count; H30-23–26: no-match vs false-positive recommendations; H30-27–30: clarification vs fabricated context. Nếu policy hiện tại trả candidates ở các case này, ghi failure; không thêm riêng một abstention oracle vào evaluator để làm thành công. Clarification có thể là lựa chọn thích hợp; phải chỉ rõ điều gì cần làm rõ và điều gì catalog không có.

Log cold/warm retrieval time, candidate IDs và components, source/input hashes; warm 3 repeats/method, interleave methods với fixed seed 20261214; cold cost báo riêng. Small sample chỉ mô tả latency, không production p95/SLO claim. Frozen output order/tie-break phải được ghi. No OpenAI/Tavily, không benchmark agents trong bộ này.

Paired uncertainty: cluster bootstrap theo `intent_group`, giữ cặp ngôn ngữ/contrast trong cùng cluster; với chỉ 7 complete-ranking groups, CI rất yếu, không dựa p-value để claim rộng. Planning threshold để người dùng duyệt: delta nDCG@3 ≥0.05 absolute và interval >0 mới gọi gain trên pilot; nếu không đạt hoặc quá ít labels thì kết luận chưa có evidence. So sánh M−C cần thiết trước claim pixels có đóng góp vượt encoder/text-channel effect. Giữ kết quả null/negative.

## Approval và freeze gate

1. Duyệt phạm vi text-query/photo-gallery, 30 query texts, main/hard/soft và expected handling; xác nhận chấp nhận known-intent/shared-catalog limitation.
2. Duyệt/sửa nhãn cùng lý do, source/variant, đặc biệt 12 U ở H30-11–14 và 56 U ở H30-19–22. Nhãn null của 4 ambiguous cases không phải missing annotation vô tình.
3. Nếu chưa đủ evidence, giữ U hoặc sửa case **trước freeze**; không bổ sung ảnh/dữ liệu trong nhiệm vụ hiện tại. Không ép U thành 0 để có metrics.
4. Sau approval rõ ràng mới tạo immutable frozen version, checksum code/data/query/qrels/model/config/dependencies; review lại hash nếu source đổi. Draft manifest hiện tại chỉ ghi fingerprint để phát hiện thay đổi, không là approval.
5. Approval cases/labels không tự cho phép chạy. Cần câu lệnh người dùng rõ ràng cho execution; runner chưa được viết/chạy. Không scheduling hoặc auto-run sau một khoảng chờ.
6. Sau final test, không sửa cùng version rồi chạy lại để báo improved held-out score. Chuyển failure về dev cho version tương lai và tạo held-out mới; mọi rescore/label correction phải version/audit rõ.

Chưa commit/push. Existing data, dev files, source, index và historical results giữ nguyên.
