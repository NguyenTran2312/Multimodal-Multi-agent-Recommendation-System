# Kết quả chạy pilot 0 đồng — 13/12/2026

Đã chạy thật chuỗi **dữ liệu → schema → MiniLM/CLIP → Chroma → truy hồi hai kênh → fusion/reranking** trong repo hiện có. Build index mất **56,23 giây**, không tính thời gian cài môi trường và tải trọng số. Chi phí dịch vụ trả phí: **0 đồng; không gọi OpenAI/Tavily**. Chưa chạy hội thoại và sinh câu trả lời qua các agents dùng LLM.

Repo: `https://github.com/NguyenTran2312/Multimodal-Multi-agent-Recommendation-System.git`, clone tại `Recommendation System/repo`, commit `a16c6794ba306538aab2a6d97fb1d082ebb6b4b6`, nhánh làm việc `codex/pilot-commons-0vnd`.

## Dữ liệu và phạm vi thay đổi

Thêm **4 ảnh gốc, 4 records theo ảnh, 2 concepts: phở bò và bánh mì kẹp**, tổng 6.925.969 bytes. Giấy phép từng ảnh: CC BY 3.0, CC0, CC BY-SA 2.0 và CC BY 4.0. Đã đối chiếu size/SHA-1 với Commons, lưu SHA-256, tên tác giả, URL nguồn, URL giấy phép và credit gốc; đã xem trực tiếp cả bốn ảnh. Xem [dataset README](../../data/pilot_commons/README.md), [attribution](../../data/pilot_commons/ATTRIBUTION.md) và [manifest](../../data/pilot_commons/manifest.json).

Records nằm ở `data/normalized/dishes.jsonl`, được kiểm tra bằng `FoodDocument` hiện có. Giá, địa điểm phục vụ, nguyên liệu đầy đủ, dị ứng, chế độ ăn và nhiệt độ phục vụ giữ unknown/empty. Tên địa điểm trong nguồn ảnh không được dùng như địa điểm của nhà hàng gợi ý. Bộ nhỏ này chưa phải catalog 14 concepts đã duyệt.

Chỉ thêm dữ liệu, provenance, log và `scripts/pilot_commons.py` để tái hiện việc tải/kiểm tra/chạy thử. **Không sửa file có sẵn của repo, không thay kiến trúc hay thêm agents.** Helper gọi nguyên hàm `scripts.build_index.build_index()` và `src.ui.chatbot.retrieve_candidates()`. Hai báo cáo audit/design ở workspace cha giữ nguyên checksum.

## Kết quả thực tế

| Bước | Kết quả |
| --- | --- |
| Tests sẵn có | 64 passed, 13 deprecation warnings, 1,10 giây; phần lớn kiểm tra logic với fixtures, không thay cho chạy mô hình thật |
| Text embedding | MiniLM thật, 384 chiều; kiểm tra riêng xác nhận chạy trên `cuda:0` |
| Image embedding | CLIP thật, 512 chiều; nhánh `dish_image` đọc pixel của 4 ảnh |
| Build index | Thành công trong 56,23 giây; 40 vectors tổng cộng |
| Đọc lại index | Tiến trình Python mới đọc được đủ collections, đúng 4 Commons IDs và metadata nguồn/license/author ở cả hai kênh |
| Image self-retrieval | 4/4 ảnh truy vấn lại chính nó đứng đầu; đây là kiểm tra tính nhất quán, không phải độ chính xác held-out |

Collections: `restaurants_text=8`, `restaurants_image=8`, `recipes_text=8`, `recipes_image=8`, `dish_text=4`, `dish_image=4`, `review_text=0`. Các restaurant/recipe records là dữ liệu demo có sẵn; kênh image của chúng nhúng caption/text theo code gốc. Bốn Commons records thêm mới có embedding ảnh thật. Bằng chứng giấy phép của pilot áp dụng cho bốn assets thêm mới.

Truy vấn đi qua router, tìm kiếm text + CLIP text-to-image, fusion và reranker có sẵn. Preferences được đưa vào dưới dạng fixture cấu trúc rõ ràng, không qua LLM extraction.

| Truy vấn | Top-1 / kết quả | Thời gian |
| --- | --- | --- |
| `Món phở bò` | Phở bò, `commons:130623310` | 0,441 giây |
| `Beef pho noodle soup dish` | Phở bò, `commons:3516663` | 0,125 giây |
| `Món bánh mì kẹp thịt heo` | Bánh mì thịt heo, `commons:86440425` | 0,151 giây |
| `Vietnamese pork banh mi sandwich dish` | Bánh mì thịt heo, `commons:86440425` | 0,127 giây |
| Phở, bắt buộc cuisine Japanese | Không có candidate | 0,151 giây |
| Phở, bắt buộc location Hà Nội | Không có candidate | 0,132 giây |
| `Món chay, ưu tiên vegetarian food` | Vẫn ra phở bò, `commons:130623310` | 0,109 giây |

Sáu smoke checks về nhóm món top-1 và hard filters đều đạt. Kết quả location rỗng vì metadata unknown, không chứng minh rằng món không tồn tại tại Hà Nội. Lần chạy này chưa gán relevance 0–2/U và chưa đánh giá 10 dev/30 held-out; không suy ra accuracy từ bảng này.

**Hạn chế quan sát được:** soft preference `dietary_preferences=["vegetarian"]` vẫn trả món phở bò và gắn `match_type=exact`. Nhánh retrieval hiện chỉ đưa cuisine/budget/price/location/atmosphere vào soft ranking; dietary preference chưa được xử lý ở đó. Records có `vegetarian=None`, không có bằng chứng món chay. Chưa sửa logic này trong phạm vi thêm dữ liệu/chạy thử. Mỗi ảnh cũng vẫn là một candidate riêng theo indexer gốc, nên hai ảnh cùng concept có thể cùng xuất hiện trong top-3.

## LLM và cách chạy lại

Đã chạy `scripts/smoke_test.py` với API key để trống có chủ ý. Nó in `OPENAI_API_KEY is not configured...` rồi exit 0; đây là nhánh dừng vì cấu hình, **không phải hội thoại end-to-end thành công**. Không dùng mock LLM để mô tả như kết quả sinh thật.

Tại checkout `repo`:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts\pilot_commons.py run
```

Lệnh chạy lại dùng cache local và upsert IDs cố định vào `data/chroma`, không gọi LLM. Nếu cần tải lại models: `python scripts/pilot_commons.py models --ranged-download`. CLIP được xác minh SHA-256 `a63082132ba4f97a80bea76823f544493bffa8082296d62d71581a4feff1576f`; revisions được lưu trong `models.json`. Đã dùng tải HTTP ranges khi kết nối tải file lớn bị đứng.

Môi trường riêng `.venv` trong repo tái sử dụng thư viện nặng qua `.pth` đọc từ môi trường FinAgent; các gói còn thiếu được cài vào `.venv` mới, không cài/thay dependency trong FinAgent. Vì vậy môi trường này phụ thuộc đường dẫn thư viện của máy hiện tại. Phiên bản thực tế nằm ở [environment.json](../../data/pilot_commons/environment.json).

Artifacts: [kết quả JSON và candidates đầy đủ](../../data/pilot_commons/run_results.json), [kiểm tra persistence bằng tiến trình mới](../../data/pilot_commons/persistence_check.json), [log inference](../../data/pilot_run.log), [log tests](../../data/pilot_pytest.log), [log app smoke](../../data/pilot_commons/app_smoke.log).
