# DEV-03–07 — nối input ảnh/combined và chạy pipeline local

Đã nối ảnh từ Gradio qua state của graph đến retrieval hiện có, chạy đúng năm cases bằng CLIP/MiniLM/Chroma thật ngày **14/12/2026**. Giữ nguyên các node, edges, agents, models, fusion weights và catalog/index. **0 paid API calls**. Chế độ chạy local dừng sau node `retrieve` của cùng graph để không gọi các agents dùng LLM; chưa phải phép chạy toàn bộ conversational generation.

## Kết quả chạy thật

| Case | Input | Kết quả theo thứ tự | Trạng thái / phần còn thiếu |
| --- | --- | --- | --- |
| DEV-03 | Chỉ ảnh bánh xèo | **Bánh xèo → Bánh cuốn nhân thịt → Cơm tấm sườn** | `retrieval_only`: ảnh thật đi qua graph tới image encoder, không đổi ảnh thành caption để query. Đã có ảnh/evidence identity; chưa có visual relevance judgments đã freeze. |
| DEV-04 | Chỉ ảnh phở gà | **Phở gà → Bún bò Huế → Hủ tiếu Nam Vang nước** | `retrieval_only`: chạy được đường ảnh. Case dễ nhầm không tự nhận U; cần annotation theo evidence để kết luận relevance của từng candidate. |
| DEV-05 | Ảnh bún bò Huế + “Gợi ý món có hình thức gần với ảnh này; ưu tiên món nước.” | **Hủ tiếu Nam Vang nước → Bún bò Huế → Phở bò** | `retrieval_only`: cả text và pixels tham gia fusion. “Ưu tiên món nước” là soft preference; cả ba kết quả có metadata xác nhận món nước. Chưa gán relevance từ độ gần CLIP. |
| DEV-06 | Ảnh phở gà khác + “Tôi muốn một món khác món trong ảnh, nhưng vẫn là món dạng sợi.” | **Hỏi xác nhận món trong ảnh; chưa trả candidates** | `needs_clarification`: CLIP image nearest là hủ tiếu trong khi nguồn ảnh xác nhận phở gà; không thể lấy nearest-neighbor làm identity chắc chắn cho hard exclusion. Chưa có câu trả lời xác nhận thực từ người dùng. |
| DEV-07 | Ảnh gỏi cuốn + “Gợi ý món có cách trình bày gần ảnh này, nhưng bắt buộc ăn nguội; ưu tiên dạng cuốn.” | **Rỗng vì chưa đủ evidence trên cùng phiên bản có ảnh** | `no_match` với reason `no_image_record_with_required_evidence`. Tất cả 16 photo variants thiếu nhiệt độ phục vụ; `recipe_profile_10` có evidence nhiệt độ phòng nhưng không có ảnh gắn đúng recipe version. Đây là thiếu evidence, không phải verified no-match cho mọi phiên bản món. |

Đã thử riêng **DEV-06 với concept `pho_ga` được cung cấp tường minh từ evaluation truth** để kiểm chứng nhánh xác nhận: trả **Hủ tiếu Nam Vang nước → Phở bò → Cao lầu**. Không còn phở gà; tất cả kết quả có metadata dạng sợi. Đây là **confirmation control**, không phải kết quả nhận diện tự động và không phải người dùng thực đã xác nhận. Kết quả case gốc vẫn là `needs_clarification`.

Không gán nhãn 0/1/2/U cho năm cases ảnh trong lượt này; chưa có qrels thị giác đã freeze nên không công bố accuracy/nDCG. Bộ ảnh và đặc điểm thị giác đã chuẩn bị ở lượt trước; các trục so sánh similarity/presentation vẫn cần duyệt trước annotation. “Chạy được retrieval” không đồng nghĩa mọi món trong top-3 đều relevant.

## Đường input và xử lý mới

`Gradio MultimodalTextbox → handle_message → CompiledGraphWorkflow.recommend → RecommendationState → retrieve node → retrieve_candidates → VectorStore.search → ImageEmbedder.embed_images`.

- **Image-only:** query text để trống, bỏ nhánh MiniLM; pixels được CLIP encode để tìm gallery. Không cấp caption, tên file Commons, concept ID hoặc mapping evaluation cho retrieval.
- **Combined:** text vào MiniLM và resolver preferences hiện có, pixels vào CLIP; hai nhánh dùng `fuse_rank` và reranker hiện có. Không đổi các weights. Query có ảnh trong pilot áp dụng cho catalog dish hiện hành, không bổ sung image-to-restaurant hoặc image-to-recipe tasks.
- Candidate có yêu cầu hình thức phải có ảnh trên **chính record/variant đó**. Record recipe chỉ có text bị loại khỏi nhánh visual; không ghép recipe assertion với ảnh khác phiên bản chỉ vì chung concept. Không gọi web fallback để bù ứng viên thiếu evidence visual.
- Thêm form `noodle` để nhận cả `noodle_soup` và `noodle_dish`; unknown không đáp ứng điều kiện dạng sợi bắt buộc. “Ưu tiên món nước” được giữ soft. Các trường dietary, nhiệt độ và tên món bắt buộc trước đây vẫn được áp dụng.

### DEV-06: loại concept có xác nhận

Yêu cầu khác món trong ảnh được biểu diễn bằng `different_from_image`. Nearest gallery images chỉ dùng làm gợi ý cho câu hỏi xác nhận; không phải classifier đã hiệu chỉnh confidence. Chưa có xác nhận thì trả `needs_clarification`, không đoán rồi loại sai món và không chạy các agents tiếp theo.

Giao diện có ô “Tôi xác nhận món trong ảnh”, lấy choices từ canonical IDs trong gallery. Khi được cung cấp một concept hợp lệ, backend thêm điều kiện loại **concept ID**, áp dụng cho cả text/image candidates, rồi kiểm tra lại sau fusion. Vì vậy mọi variant cùng concept bị loại; không chỉ loại một photo ID. Conditions dạng sợi/dietary/nhiệt độ vẫn giữ hiệu lực. Concept ngoài danh mục hoặc xác nhận thiếu ảnh bị từ chối rõ ràng. Khi đổi/gỡ ảnh, giao diện xóa lựa chọn xác nhận cũ.

Mapping identity trong `prepared_cases.json` chỉ phục vụ kiểm tra nguồn/annotation. Năm lượt chạy chính không nhận field này. Chỉ confirmation control riêng nhận mapping đó, được ghi rõ là oracle input trong JSON để tránh tính thành nhận diện thành công.

## Graph và chế độ 0 đồng

Graph vẫn có bảy node nghiệp vụ: `extract`, `retrieve`, `profile`, `trends`, `style`, `nutrition`, `final`; không thêm edges hoặc agents. State được mở rộng với ảnh, xác nhận concept và diagnostics. Chế độ conversational mặc định vẫn dùng các agents cũ; đường ảnh đã được nối vào callback retrieval của chế độ này.

Chế độ `retrieval_only=True` không dựng OpenAI/Tavily client, không cần API key; dùng model cache local và parser tường minh hiện có. Graph được invoke với `interrupt_after=['retrieve']`, trước các nodes phân tích/sinh câu trả lời. Output hiển thị tên món, nguồn và soft preferences chưa đáp ứng từ records, không giả lập nội dung các agents. Lượt chạy thực tế không có `profile/trends/style/nutrition/recommendations` trong state trả về.

Có thể chạy demo local từ thư mục repo bằng môi trường đã có:

```powershell
.\.venv\Scripts\python.exe -B scripts/local_multimodal_demo.py --port 7860
```

Sau đó mở `http://127.0.0.1:7860`. Nhập text, đính kèm một ảnh, hoặc cả hai. Với yêu cầu khác món trong ảnh, đính kèm ảnh, chọn món nếu biết chắc và gửi. Sau câu hỏi làm rõ, cần đính kèm lại ảnh khi gửi lượt xác nhận. Demo không public share, không tự mở browser. Ở lượt này đã kiểm tra construction/config Gradio và callback input bằng tests; chưa thử thao tác browser thủ công hoặc mở server demo lâu dài.

## Kiểm chứng và artifacts

- **154 tests pass**, 14 deprecation warnings từ dependencies: [multimodal_tests.log](../../evaluation/dev10/multimodal_tests.log). Tests mới kiểm tra pixels thay vì caption, image-only/combined, cùng variant, confirmation bắt buộc, loại nhiều variants, hard form/dietary path, cold unknown/hot, không web fallback, graph giữ trạng thái clarification và UI có input ảnh.
- Các kiểm tra integration trong lượt chạy xác nhận canonical exclusion, dạng sợi của mọi candidate control, soft soup ở DEV-05, DEV-07 không dùng recipe profile không có ảnh và không gọi agents ở retrieval-only.
- Chạy lại năm cases text trong cùng graph local: DEV-01 giữ **1,1**; DEV-02 giữ **2**; DEV-08 giữ **2**; DEV-09/10 giữ rỗng. Không ghi đè artifacts kết quả text trước.
- Index không rebuild, không thêm query assets. Counts trước/sau giữ **19 dish text records / 16 ảnh / 14 concepts**. Semantic checksum toàn bộ IDs/documents/metadata/embeddings giống trước/sau: `b4b5f8b1e1e0a50d0a4a2f26b5eae39dd65d6c9b6921d2bdda73bc452139f526`.
- Normalized data checksum giữ `8c2c6d70d789569193cdb3fa482229720c74bdaa64fa28802a25e4192359727d`. Ảnh, quyền sử dụng và attribution giữ nguyên; không tải thêm dữ liệu/models và không tác động 30 held-out cases.

[Runtime inputs](../../evaluation/dev10/image_pipeline/runtime_inputs.json) được ghi trước ranking, không có ground-truth identity. [Results JSON](../../evaluation/dev10/image_pipeline/results.json) lưu source SHA-256, graph nodes, resolved preferences, diagnostics, full candidate records/scores, timing, UI output, confirmation control và text regressions. [Run log](../../evaluation/dev10/image_pipeline_run.log) và script [run_dev_image_pipeline.py](../../scripts/run_dev_image_pipeline.py) tái lập lượt chạy trên index hiện có.

Thời gian đo một lượt: DEV-03 **42,154 s** gồm khởi đầu CLIP; DEV-04 **0,394 s**; DEV-05 **6,569 s** gồm khởi đầu MiniLM; DEV-06 **0,588 s**; DEV-07 **0,344 s**. Không dùng các số này như benchmark latency ổn định.

Các file chính: [chatbot.py](../../src/ui/chatbot.py), [recommendation.py](../../src/workflow/recommendation.py), [vector_store.py](../../src/retrieval/vector_store.py), [image_query.py](../../src/retrieval/image_query.py), [dish_constraints.py](../../src/retrieval/dish_constraints.py), [search.py](../../src/retrieval/search.py), [schemas.py](../../src/agents/schemas.py). Tests: [test_multimodal_pipeline.py](../../tests/test_multimodal_pipeline.py).

Để có recommendation tự động đáp ứng đầy đủ DEV-06 vẫn cần cơ chế xác định identity đáng tin cậy hoặc phản hồi xác nhận thật. DEV-07 cần evidence ảnh/cách trình bày và nhiệt độ trên cùng phiên bản. Để chấm relevance DEV-03–07 cần hoàn tất/freeze judgments thị giác; chưa có aggregate score hợp lệ cho bộ 10 dev cases.
