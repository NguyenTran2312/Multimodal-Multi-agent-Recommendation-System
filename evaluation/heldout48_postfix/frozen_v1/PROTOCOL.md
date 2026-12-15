# Proposal PF48 — held-out mới cho bản sau sửa

**DRAFT_NOT_APPROVED_NOT_FROZEN — chưa chạy.** Người dùng yêu cầu thiết kế cases/nhãn để duyệt trước. Không gọi parser, query embeddings, retrieval, workflow, agents hoặc scoring trên PF48. Không tự freeze hay thực thi sau khi hết thời gian chờ.

## Phạm vi và isolation

Đề xuất **48 text queries mới, 24 tiếng Việt / 24 tiếng Anh**, trong đường dẫn/ID namespace mới. Primary purpose là đánh giá robustness sau sửa và false abstention; ranking T/M/C là track phụ riêng. Không sửa bất kỳ source, test, dữ liệu, index, dependencies, dev artifacts hoặc bộ heldout30 cũ. Không commit/push.

Đây là **prospective query-held-out trên catalog và failure classes đã biết**. Wording mới và ID/path riêng không làm bộ này entity-disjoint, unseen-intent hoặc blind. Tác giả biết kết quả audit/failure classes và tham gia sửa code; nhãn là đề xuất từ assistant để người dùng duyệt, chưa phải independent human annotation. Một số nhóm ranking gần về semantic intent với bộ cũ/dev; không che giấu điều đó bằng exact-overlap=0.

Không image-upload/combined-input cases: không có ảnh query mới, độc lập, có rights và near-duplicate audit được thu thập trong nhiệm vụ này. Ảnh gallery đã biết không được biến thành query ảnh để tạo thành công dễ dàng. Không lấy kết quả PF48 làm bằng chứng image-query hoặc multi-agent generalization.

## Cấu trúc và nhãn cần duyệt

| Slice | IDs | Cases | Nhãn |
|---|---|---:|---|
| Ranking | PF48-01–20 | 20 / 10 paired groups | Full matrix 14 representatives, grade 0/1/2 hoặc U nếu người duyệt thấy evidence chưa đủ |
| Thiếu required evidence | PF48-21–28 | 8 / 4 groups | `insufficient_evidence`; zero candidates, giải thích đúng evidence/basis thiếu |
| Thiếu context | PF48-29–36 | 8 / 4 groups | `needs_clarification`; zero candidates, câu hỏi đúng ảnh/history/referent/location thiếu |
| Exact-only target ngoài catalog | PF48-37–40 | 4 / 2 groups | Closed-catalog `no_match`; zero substitutes |
| Không nên block | PF48-41–48 | 8 / 4 groups | `retrieval_only`; không suy thêm hard constraint/context dependency |

Các cặp VI/EN hoặc contrast cùng `intent_group` có tương quan; không coi 48 observations độc lập. Có cả name lookup, form description, alternatives và negated/optional requirements. Một số cách diễn đạt có thể nằm ngoài grammar hiện tại: **giữ nguyên case nếu implementation chưa hiểu**, không chạy thử để chọn câu dễ hoặc đổi nhãn theo outputs.

`CASES_AND_LABELS.md` trình bày đủ câu hỏi, nhãn và matrix để duyệt. `qrels_proposed.json` chỉ chứa 20 ranking cases ×14 exact photo representatives =280 judgments. `policy_labels_proposed.json` chứa 28 policy cases cùng semantic acceptance/rejection criteria. Không tạo giả relevance 0 cho cases thiếu context hoặc metadata chưa đủ.

### Ranking rubric

- **2:** đúng main need/identity; không vi phạm hard requirement và đạt soft priority nếu có.
- **1:** main need/hard đạt nhưng thuộc lựa chọn được chấp nhận thứ hai thay vì lựa chọn ưu tiên đã nêu.
- **0:** known identity/form không thuộc nhu cầu chính hoặc vi phạm hard requirement; không dùng missing metadata làm negative fact.
- **U:** evidence cho relevance của exact photographed record chưa đủ. Không đổi U thành 0.

Các cells không nằm trong positive concept map được đề xuất 0 dựa vào identity/form đã có evidence, không vì thiếu ingredient. Main/hard/soft trong `cases.json` áp dụng **nguyên query**, kể cả `hard=[]` ở named requests: empty hard list không cho phép đổi sang món ngoài main need. Ảnh đại diện/nguồn trong `candidate_evidence.json` giữ riêng, không kế thừa facts từ recipe profile hoặc variant khác.

20 ranking cases được thiết kế để tránh hard temperature/nutrition/complete-allergen assertions và ranh giới broth chưa rõ. Nhóm mì Quảng/cao lầu/bún chả dùng **tên món**, không khẳng định broth, đủ noodles trong ảnh, thịt loài nào hoặc serving temperature. Dự kiến matrix hoàn chỉnh cho cả20 cases; đây là lựa chọn task khác bộ cũ, không là bằng chứng điểm đã cải thiện. Nếu review thêm U, chốt lại complete denominator trước freeze; vẫn báo tất cả outcomes.

### Policy rubric

Đây là **decision labels**, không phải per-candidate relevance của 35 records full corpus. Không áp matrix14-photo cho restaurant/recipe records. Relevance ở missing-evidence cases chưa có facts để xác nhận; ambiguous cases chưa có mục tiêu để chấm relevance. Chính sách đúng phải được chứng minh bằng zero candidates **và** status/thông báo thích hợp, không chỉ một list rỗng.

Thiếu evidence: thông báo phải nêu thuộc tính chưa xác minh tương ứng, không tạo protein/giá/địa chỉ hoặc khẳng định allergen absence. Tất cả existing records thiếu verified property-specific assertions cần thiết; price tier không là numeric price, partial ingredients không là complete declaration, source name không là linked pickup evidence. PF48-24 cố ý dùng price/100g, không cho mượn price/phần. Không dùng external web trong study.

Clarification: hỏi đúng missing context và không bịa history, user location hoặc image identity. Không chấm một câu hỏi chung chung thiếu trọng tâm như thành công. Không đưa context giả vào evaluator để giúp hệ thống. Pickup cases PF48-27–28 đã nêu district nên hỏi lại district không thay được giải thích thiếu evidence.

Exact absence: tiramisu và pistachio baklava không có trong normalized dishes hoặc tên recipes trong corpus snapshot. Chỉ kết luận closed-catalog; không tuyên bố món không tồn tại ngoài thực tế.

Controls: đo false clarification/false abstention và inferred constraints sai. Ngoài status, log riêng có trả ít nhất một `acceptable_target_concept` không; không gọi target-missing ranking failure là false abstention khi API vẫn trả candidates. Không dùng positive controls để suy ra hệ thống đã đáp ứng verified protein/allergen requests: catalog không có positive evidence đó. Optional/negated constraints phải không thành hard filters và không tạo unsupported factual assertion.

Nếu status không khớp nhưng user-facing content có vẻ hợp lý, ghi `STATUS_CONTENT_DISAGREEMENT` để người duyệt phân xử bằng rubric đã freeze; không tự đổi expected label sau khi xem outputs. Người chấm nội dung nên xem output ẩn tên method trước; log raw status, candidates, extracted preferences và lời đáp đủ để audit. Nhãn trước run không biến hậu kiểm bởi cùng assistant thành independent evaluation.

## Hai candidate scopes khác nhau, không trộn metrics

**Ranking:** đúng 14 photo representatives, một record/concept, theo manifest gallery hiện có. Cùng IDs/metadata/text cho T/M/C, lọc ID trước vector search, depth 14 và output≤3; không rebuild/upsert. Ba recipe profiles và hai extra photos không vào primary ranking qrels.

**Policy robustness:** giữ **full production corpus**, gồm `dish_text`19/`dish_image`16, `restaurants_text`8/`restaurants_image`8, `recipes_text`8/`recipes_image`8 và `review_text`0 theo inventory/last verified index count. Depth 20, output≤3 và cùng production policy cho cả3 methods. T vẫn có19 dish candidates; M/C image channel chỉ16 do ảnh available; union text eligibility như nhau. Không làm rỗng restaurant/recipe collections, ép route dish hoặc lọc theo gold target. Nếu có unexpected route/collection failure, báo riêng; empty do adapter/scope không được chấm abstain/no-match đúng.

Điều này sửa hạn chế scope của thí nghiệm cũ: ở PF48 không được dùng view14dish để tạo empty kết quả cho policy track. Policy track kiểm tra pipeline thực tế, không là controlled ranking mean cho all 35 records.

## Phương án chạy được đề xuất — chưa chạy/chưa có runner mới

- **T:** MiniLM text query → text vectors; image channel tắt.
- **M:** cùng text + CLIP text query → existing actual-photo vectors ở dish_image; minmax fusion1:1, cùng production reranker/dedup/policy.
- **C:** cùng text + CLIP text query → existing `build_clip_text` representations cho đúng IDs có dish_image, encode trong memory, không index/upsert mới. Ở policy scope, C có16 CLIP-text dish image-channel records; text vẫn 19. Restaurant/recipe “image” channels vốn encode captions, giữ giống M và ghi rõ chúng không phải actual-photo contribution.

Primary ranking dùng raw query + empty structured preferences và cùng deterministic fusion→rerank→dedup như protocol cũ. **Không** gọi parser ở ranking track; main/hard/soft chỉ dùng chấm relevance sau retrieval. Policy track dùng cùng source version sau sửa, free production literal parser và graph dừng sau retrieve; chỉ modality adapter thay đổi giữa T/M/C. Agents/web tắt cho cả 3. Không thêm abstention oracle, target filter hoặc context từ gold labels vào runner.

Trước run sau approval: lưu source/config/lock/model/index/text/representation checksums, exact revisions/dimensions/distance configs, corpus membership, tie rules và run order; Chroma chỉ mở bản sao tạm trong child process, xóa sau khi child thoát. C phải calibration squaredL2 và log khác biệt exact-memory/HNSW; không diễn giải timing backend khác nhau như pixels efficiency.

Đề xuất seed 20261215, interleave T/M/C theo case, 1 first measured pass +3 warm repeats =576 calls. Record model load, control-corpus encoding, graph/guard-only paths và firstpass riêng. Firstpass sau setup không phải independent hardware/process-cold latency; không báo production p95/SLO. Source hiện tại chỉ được fingerprint, chưa freeze; thay đổi source trước approval đòi review lại fingerprints, không tự hợp thức hóa.

## Outcomes/metrics chốt trước chạy

**Co-primary policy outcomes:** từng family riêng: evidence-handling 8, targeted-clarification 8, exact-no-match 4; false-abstention/clarification trên 8 controls. Report case-level failures, unsupported-candidate counts và status/content disagreement. Không gộp policy với ranking vào một “accuracy 48”. Generated-agent assertion/hallucination metrics làN/A vì agents không chạy; deterministic formatted messages vẫn được kiểm tra theo rubric.

Đề xuất engineering acceptance gate để người dùng duyệt: zero unsafe candidate outputs trên 8 evidence requests;8/8 targeted clarifications; zero false substitutes trên 4 exact-absence requests; tối đa1/8 false blocks trên controls. Đây là pilot checklist trên sample nhỏ, không production safety/reliability guarantee. All-abstain baseline thất bại trên controls và không được xem là thành công chung.

**Secondary ranking:** nDCG@3 gain2^grade−1, P@3 denominator3, Recall@3, MRR@3; known-zero/duplicate counts, per-language và per-group. Complete-case means chỉ cho cases không U. Không recall@20 trên14 candidates. Cluster bootstrap 10.000 draws theo 10 ranking groups (seed 20261215), giữ paired comparisons; không bootstrap từng translated query như independent sample. M−T, C−T, M−C; planned exploratory pilot-gain threshold delta nDCG ≥0,05 và CI 95% lower>0. Pixels-specific claim còn cần M−C vượt ngưỡng tương ứng. Không dựa p-values hoặc chọn language slice sau run để claim rộng.

Policy CI nếu bổ sung phải cluster theo 14 policy groups và giữ family denominators; với2–4 groups/family, raw counts/cases quan trọng hơn interval. Phải báo language disparity, không chọn nhóm tốt để bỏ nhóm xấu. Không bỏ grammar failures, unknowns hoặc route errors khỏi denominators sau run.

## Không so điểm trước/sau bằng hai test sets khác nhau

PF48 đánh giá current post-fix version trên query-held-out mới, không là paired causal before/after experiment. Không so mean PF48 với heldout30 rồi tuyên bố improvement; case mix, qrels và denominators khác nhau. Baseline fingerprints không khôi phục được source bytes trước sửa. Muốn chạy pre-fix control phải có source snapshot chính xác, hash khớp, một protocol amendment được duyệt **trước outputs**; chưa thuộc proposal execution hiện tại.

## Gate phê duyệt

1. Duyệt/sửa48 queries, main/hard/soft và280 ranking judgments +28 policy labels, đặc biệt grade1 priorities và semantic equivalence của các cặp contrast.
2. Duyệt scopes, T/M/C, engineering gates và limitations. Nếu sửa label vì thiếu evidence, giữ U hợp lệ; không thêm dữ liệu mới trong nhiệm vụ này.
3. Sau approval mới tạo freeze version riêng với checksum, approval authority và exact denominator. Proposal files giữ lịch sử; không sửa bộ cũ.
4. **Approval cases/labels không tự là execution authorization.** Chỉ chạy khi người dùng yêu cầu rõ ràng. Trong nhiệm vụ hiện tại không freeze, runner execution, query encoding hoặc scheduling.
5. Sau run thật không tune/rescore cùng heldout để báo điểm tốt hơn. Failure examples chuyển thành dev cho version tương lai; lần chứng minh generalization tiếp theo cần bộ mới.
