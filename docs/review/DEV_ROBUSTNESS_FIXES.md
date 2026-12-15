# Sửa robustness trên dev — 2026-12-15

Đã sửa các nhóm lỗi thiếu evidence, thiếu context và exact-only fallback trong bản local. **315 tests qua**, trong đó **83 regression tests mới**; demo retrieval-only với model/index thực qua **24/24 cases dev**. Đây là kết quả phát triển trên dev, không phải điểm held-out mới.

## Hành vi sau sửa

| Tình huống | Hành vi |
|---|---|
| Protein tối thiểu mỗi phần, giá VND tối đa mỗi phần | Chỉ nhận record có giá trị, đơn vị/basis và evidence đã xác nhận cho đúng record. Không đổi g/100 g thành g/phần hoặc tự quy đổi tiền tệ. |
| Yêu cầu loại trừ allergen | Cần declaration đầy đủ và assertion loại trừ allergen đã xác nhận; không suy ra an toàn từ việc ingredient không xuất hiện. Ingredient có bằng chứng mâu thuẫn không được bỏ qua. |
| Địa chỉ nhận món đã xác minh | Cần địa chỉ, nguồn và record identity; nếu có location yêu cầu thì phải khớp. Không lấy tên món hoặc caption làm địa chỉ. |
| Evidence thiếu hoặc không hợp lệ | `insufficient_evidence`, không trả recommendations; thông báo thiếu thông tin theo ngôn ngữ câu hỏi. |
| Evidence hợp lệ nhưng vi phạm bound/location | `no_match`; không đánh đồng với unknown và không nới hard constraint. |
| Thiếu ảnh, món đang được nhắc đến, đơn trước hoặc vị trí | `needs_clarification`, hỏi đúng thông tin thiếu trước preference extraction, retrieval và agents. |
| Có ảnh; context bị phủ định; vị trí được nói rõ trực tiếp | Không hỏi lại sai vì guard tương ứng. Image confirmation/form guard hiện có vẫn hoạt động. |
| Chỉ nhận một tên món, không thay thế | Giữ target để lọc theo tên; món không có trong kết quả không được thay bằng top-k không liên quan. Không dùng danh sách tên món hoặc nhãn benchmark trong code. |
| Soft wording và hard wording cùng câu | Giữ hard requirement riêng, không bỏ vì có “prefer/ưu tiên”; các soft/negated requests trong grammar được hỗ trợ không tự thành hard filters. |

## Thay đổi implementation

- `src/retrieval/request_policy.py` mới: context guard, literal evidence/target extraction, kiểm tra evidence ba trạng thái và kết quả block có kiểu rõ ràng.
- `StrictConstraints` thêm các trường tùy chọn cho protein, giá VND/basis inclusive, allergen và địa chỉ nhận món. Mặc định `None` giữ hành vi của các structured constraints cũ.
- `resolve_dish_preferences` hợp nhất yêu cầu mới với dietary/form parser hiện có. Numeric bounds không bị nới khi có thêm yêu cầu literal chặt hơn.
- `retrieve_candidates` kiểm tra evidence trước rerank/dedup/top-3. Các yêu cầu evidence mới chỉ dùng nguồn local đã đủ assertion; không rơi sang web fallback để bù bằng snippet hoặc suy luận. Web location/budget filtering cũ được giữ nguyên.
- Cả workflow thường và LangGraph truyền `needs_clarification`/`insufficient_evidence` cùng thông báo, bỏ qua conversational agents khi bị block. Workflow boundary cũng kiểm tra evidence trên candidates không rỗng từ retriever khác.
- UI hiển thị câu hỏi context hoặc thông báo thiếu evidence; clarification về history/location không bị nối hướng dẫn xác nhận ảnh.

## Evidence contract cho records được curate trong tương lai

Không thêm các facts sau vào dữ liệu hoặc index hiện có. Các positive fixtures chỉ nằm trong tests.

Mỗi property cần `K_verified=true`, `K_evidence_source` là URL http(s), và `K_evidence_record_id` khớp candidate ID; nếu metadata có `id` thì nó cũng phải khớp. K là `protein`, `price`, `allergen` hoặc `pickup`. URL/flags là assertion từ nguồn curate đáng tin cậy, không phải kết quả công cụ tự xác minh trang web.

| Property | Assertions bổ sung bắt buộc |
|---|---|
| Protein | `protein_g_per_serving` là số hữu hạn, không âm; `protein_unit="g/serving"`. |
| Giá | `price_vnd_per_serving` là số hữu hạn, không âm; `price_currency="VND"`, `price_basis="serving"`. “Under/dưới” dùng `<`; “at most/tối đa” dùng `≤`. |
| Allergen | `ingredients_complete=true`, cùng `<allergen>_free_verified=true` cho từng yêu cầu. False hoặc ingredient mâu thuẫn không được coi là phù hợp. |
| Pickup | `pickup_address` là chuỗi không rỗng; `pickup_location` hợp lệ khi có location yêu cầu. So khớp location chính xác sau chuẩn hóa cơ bản; không substring District 8 với District 18. |

Generic `source_url`, tên món, partial ingredient list, ảnh gần nhất và facts của variant khác không thay được contract này. Catalog hiện tại chưa có assertions cần thiết nên abstention là kết quả đúng cho các yêu cầu mới tương ứng. Không tạo giá, nutrition hoặc địa chỉ để làm test qua.

## Regression và kiểm tra thực tế

[Dev manifest](../../evaluation/dev_robustness/v1/cases.json) có 24 câu mới: 8 thiếu evidence, 8 thiếu context, 4 exact-only target ngoài dữ liệu và 4 ordinary controls. [83 tests mới](../../tests/test_dev_robustness.py) bao gồm các câu này cùng positive/negative fixtures, unit/basis mismatch, source-record mismatch, NaN/bool, thiếu provenance, xử lý trước top-3/dedup, context negation, soft/hard scope và cả hai workflow.

Reviewer đọc source một lần và tái hiện ba lỗi biên bằng fixtures: “prefer … and must …”, giá mỗi 100 g, và “rich in protein” sau “near me”. Đã thêm tests thất bại rồi sửa cả ba; giữ log red/green trong thư mục dev. Không nhờ reviewer chạy model hoặc đọc index gốc.

| Kiểm tra | Kết quả |
|---|---|
| Targeted regression cuối | 83 passed; [JUnit](../../evaluation/dev_robustness/v1/regressions_final.xml). |
| Toàn bộ suite cuối | 315 passed, 1 dependency deprecation warning từ Chroma; [log](../../evaluation/dev_robustness/v1/full_suite_final.log). |
| Free local demo, bản source cuối | 24/24 expected statuses; [results](../../evaluation/dev_robustness/v1/local_run_v2/results.json), [completion](../../evaluation/dev_robustness/v1/local_run_v2/COMPLETION.json). |
| Dev outcomes trên index thực | 8 insufficient_evidence, 8 needs_clarification, 4 no_match, 4 retrieval_only. |
| Environment | .venv-local preflight không có problems; pip check sạch; không đổi dependencies. |
| Git hygiene | git diff --check sạch; chưa commit/push. |

Demo dùng toàn bộ index production hiện có: dish_text 19, dish_image 16; restaurant/recipe collections vẫn được cung cấp. Không dùng scoped held-out pool làm rỗng routing. Model MiniLM/CLIP được mở từ cached revisions đã có, offline, không OpenAI/Tavily hoặc conversational agents. Chroma chỉ mở bản sao tạm, parent xóa sau khi child thoát.

Hai lượt **dev** được giữ: `local_run_v1` trước ba sửa lỗi reviewer và `local_run_v2` sau sửa. Không thay kết quả cũ; source fingerprints được lưu riêng từng lượt. Các ordinary controls chỉ kiểm tra routing/availability/status, không chứng minh chất lượng hoặc độ đúng location của ranking.

## Isolation và limitations

- Tất cả file có sẵn thuộc `evaluation/heldout30`, `evaluation/dev10` và `data` phải khớp baseline trước nhiệm vụ. Kết quả verification nằm ở [dev verification](../../evaluation/dev_robustness/v1/VERIFICATION.json). Không sửa proposal, frozen labels/cases/implementation snapshots, raw results, analysis cũ hoặc index gốc.
- Chỉ bốn file source có sẵn được sửa trong nhiệm vụ này: schemas, dish_constraints, chatbot và recommendation workflow. Các thay đổi sẵn có khác được giữ nguyên; module/tests/script/docs mới được thêm riêng.
- Source mới có checksum khác source của thí nghiệm held-out lịch sử. Frozen runner cũ từ chối chạy source mới là hành vi đúng; không sửa manifest để hợp thức hóa bản mới và không rescore held-out.
- Dev examples được viết sau khi biết failure classes, có thể dùng trong implementation. 83 tests/24 statuses không phải 83/24 quan sát độc lập và không chứng minh generalization. Cần held-out mới cho đánh giá version tiếp theo.
- Parser vẫn là grammar VI/EN có giới hạn, hỗ trợ một số numeric forms, allergens và context cues; không phải NLU đầy đủ. Unknown grammar/implicit references/currencies/nutrition properties khác cần mở rộng trên dev trước khi claim hỗ trợ. Positive scalar facts cần ingestion/curation đúng contract; không tự khẳng định records hiện tại có chúng.
- Không đánh giá câu trả lời do agents sinh, đảm bảo không cross-contamination, venue freshness hoặc serving-weight conversion. Khả năng abstain không bổ sung facts mà dữ liệu chưa có.

Chạy lại tests: `.venv-local\Scripts\python.exe -B -m pytest -q -p no:cacheprovider`.

Chạy lại demo **dev**, giữ lượt cũ: `.venv-local\Scripts\python.exe -B scripts/check_dev_robustness.py --output evaluation/dev_robustness/v1/local_run_v3`. Lệnh từ chối overwrite và kiểm tra protected hashes trước/sau; chưa chạy lượt v3.
