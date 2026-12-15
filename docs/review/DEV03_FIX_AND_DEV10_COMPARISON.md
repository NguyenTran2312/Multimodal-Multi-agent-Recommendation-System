# Sửa hai gợi ý sai DEV-03 và so sánh đủ 10 dev cases

Đã tìm nguyên nhân, sửa trong node retrieval hiện có và chạy lại **cả 10 cases trên hai protocol**: frozen representatives và full-gallery diagnostic. **DEV-03 đổi từ Bánh xèo=2 → Bánh cuốn=0 → Cơm tấm=0 thành chỉ Bánh xèo=2**. Chín case còn lại giữ nguyên thứ tự candidate IDs, nhãn và trạng thái. Không đổi nhãn freeze v1, catalog/index, models, graph/agents hoặc fusion weights. Chi phí trả phí **0 đồng**.

Lượt so sánh hoàn tất ngày **14/12/2026**. Chạy graph thật đến retrieval bằng model cache local; không gọi LLM sinh câu trả lời hoặc dịch vụ trả phí. Đây là sửa/kiểm chứng trên dev; không sử dụng held-out cases.

## Nguyên nhân có bằng chứng

DEV-03 chỉ có ảnh. Nhánh MiniLM không chạy, CLIP lấy các ảnh gallery gần nhất. Không có text preferences nên `preference_mismatches=[]`; mọi ứng viên được gắn `match_type=exact`, dù tag này chỉ nói không lệch preferences đã cấu trúc, chưa xác nhận relevance thị giác.

Sau đó đường chọn kết quả lấy đến ba ứng viên. Không có kiểm tra cấu trúc thực phẩm, nên similarity về đĩa/topping/bố cục có thể đưa món khác dạng vào danh sách. Min-max normalization chỉ chuẩn hóa thứ hạng tương đối trong pool, không phải xác suất phù hợp.

| DEV-03 trước sửa | Raw distance | Image score sau min-max, frozen pool | Nhãn đã freeze |
| --- | ---: | ---: | ---: |
| Bánh xèo `commons:149678602` | 0,3779 | 1,0000 | 2 |
| Bánh cuốn `commons:35190579` | 0,4055 | 0,8918 | 0 |
| Cơm tấm `commons:4277475` | 0,4436 | 0,7429 | 0 |

Trên gallery đầy đủ, hai score tương đối sai còn là 0,9268 và 0,8260 dù raw distances và nhãn không đổi. Điều này cho thấy không nên dùng riêng một ngưỡng min-max score để xác nhận relevance giữa các pool khác nhau. Baseline thực tế được giữ nguyên tại [before_results.json](../../evaluation/dev10/dev03_fix/before_results.json), đồng nhất byte-for-byte với kết quả frozen v1 trước sửa.

## Thay đổi cuối cùng

Thêm kiểm tra **dạng món cho image-only** bằng chính CLIP hiện có và metadata `dish_form`. Dùng hai mô tả trung tính cho mỗi nhóm sẵn có: noodle soup, noodle dish, soft roll, pancake/crepe, rice dish và sandwich. Không có tên món Việt, DEV ID, query filename, approved label hoặc expected ranking trong code production mới.

Tính prototypes từ hai mô tả mỗi nhóm; query pixels được encode bằng CLIP. Form đứng đầu theo prototype trung bình cần:

1. Có cosine similarity tối thiểu 0,20 và không hòa số học (`epsilon=1e-6`).
2. Trùng `dish_form` của ảnh gallery gần nhất.
3. Có ít nhất 2/3 phiếu khi xét hai prompt banks và metadata của ảnh gallery gần nhất.

Khi đủ các điều kiện, giữ các candidates có cùng form và cho pipeline rerank/dedup như trước; không bù các vị trí còn thiếu bằng món khác dạng. Nhiều candidate cùng form vẫn có thể được trả, không hardcode chỉ lấy top-1. Nếu tín hiệu không rõ hoặc bất đồng với gallery thì hỏi thêm mô tả, không đoán thành exact identity.

Trong lượt thật, DEV-03 có mean-form `pancake`; hai prompt banks chọn `pancake` và `rice`, nearest-gallery form là `pancake`: 2/3 phiếu nên giữ pancake candidates. Chỉ có một photo variant pancake trong catalog hiện tại. DEV-04 có ba phiếu `noodle_soup`, giữ được top-3 trước đó. Các score và IDs bị loại/giữ đều lưu trong image diagnostics của kết quả.

Đây là heuristic cấu trúc phát triển trên dev, không phải classifier có confidence đã hiệu chỉnh. Một thử nghiệm ban đầu với cosine-gap cố định 0,03 quá thận trọng và sẽ hỏi lại cả DEV-03/04; đã bỏ quy tắc đó trước lượt đánh giá cuối. [Policy cuối](../../evaluation/dev10/dev03_fix/final_form_policy.json) và diagnostics ban đầu được lưu riêng, không chỉnh qrels để hợp kết quả. Các prompt banks và nearest-gallery evidence dùng chung CLIP, không được coi là các phép đo độc lập thống kê.

**Text/combined** giữ cách diễn giải yêu cầu qua text hiện có. Không áp dụng gate image-only cho DEV-06 vì case đó yêu cầu món khác món trong ảnh. Cơ chế xác nhận identity, dietary, nhiệt độ, kiểm tra cùng variant và không web fallback khi thiếu visual evidence giữ nguyên.

Hai file production thay đổi: [image_query.py](../../src/retrieval/image_query.py) và [chatbot.py](../../src/ui/chatbot.py). Thay đổi evaluator cho phép lưu một run directory mới, ghi checksum source hiện hành và so sánh với baseline khi code đã thay đổi; không ghi đè bundle nhãn hoặc kết quả cũ.

## Trước/sau trên đủ 10 cases

Các nhãn dưới đây thuộc **14 representatives đã freeze**. Thứ tự tên món cũng được kiểm tra bằng ID, không chỉ so nhãn.

| Case | Trước | Sau |
| --- | --- | --- |
| DEV-01 | Phở bò **1** → Bún bò Huế **1** | Giữ nguyên |
| DEV-02 | Gỏi cuốn recipe **2** | Giữ nguyên |
| **DEV-03** | Bánh xèo **2** → Bánh cuốn **0** → Cơm tấm **0** | **Chỉ Bánh xèo 2** |
| DEV-04 | Phở gà **2** → Bún bò Huế **2** → Hủ tiếu Nam Vang **2** | Giữ nguyên |
| DEV-05 | Hủ tiếu Nam Vang **2** → Bún bò Huế **2** → Phở bò **2** | Giữ nguyên |
| DEV-06 | Cần xác nhận món trong ảnh; không trả candidates | Giữ nguyên |
| DEV-07 | Abstain vì thiếu evidence nhiệt độ trên phiên bản có ảnh | Giữ nguyên |
| DEV-08 | Gỏi cuốn recipe **2** | Giữ nguyên |
| DEV-09 | Abstain vì chưa xác nhận ít cay | Giữ nguyên |
| DEV-10 | Abstain vì catalog không có sushi nigiri | Giữ nguyên |

**Full-gallery diagnostic cũng chỉ đổi DEV-03**. DEV-05 vẫn trả ảnh phở bò `commons:130623310` thay vì representative `commons:3516663`; tiếp tục ghi `UNJUDGED_VARIANT`, không chuyển nhãn giữa ảnh và không tự tạo nhãn mới. DEV-06 confirmation control riêng vẫn trả Hủ tiếu / Phở bò / Cao lầu, đều nhãn 2; không tính control như nhận diện tự động hoặc case chính.

## Metrics và U giữ nguyên

| DEV-03 | Trước | Sau |
| --- | ---: | ---: |
| Gợi ý nhãn 0 được trả | 2 | **0** |
| Gợi ý nhãn 2 được trả | 1 | **1** |
| Tổng gợi ý trả về | 3 | **1** |
| P@3, mẫu số cố định 3 | 0,3333 | **0,3333** |
| Recall@3 | 1,0000 | **1,0000** |
| nDCG@3 | 1,0000 | **1,0000** |
| MRR@3 | 1,0000 | **1,0000** |

Số ứng viên đã xác minh phù hợp trong output của DEV-03 đổi **1/3 → 1/1**; đó là mô tả với mẫu số thay đổi, không gọi thành P@3=1. Việc sửa này giảm gợi ý sai, giữ nguyên positive ở hạng 1; không làm các ranking metrics hiện tại tăng một cách giả tạo.

Trên toàn bộ lượt chính, 13 candidates trước sửa (**9 nhãn 2, 2 nhãn 1, 2 nhãn 0**) còn 11 (**9 nhãn 2, 2 nhãn 1, 0 nhãn 0**). Đây không phải accuracy của 10 cases. **18 U trong 140 qrels giữ nguyên**: DEV-01 có 5; DEV-04/05/06 mỗi case 1 bún chả; DEV-07 có 2; DEV-08 có 1; DEV-09 có 7. Không có U được trả nhưng các U trong pool vẫn chặn full metrics theo policy đã dùng.

DEV-02 giữ nDCG@3 **0,8262**, P@3 **0,3333**, Recall@3 **0,5**, MRR@3 **1**. Chỉ DEV-02/03 có đủ điều kiện cho trọn bộ metrics; không có aggregate hợp lệ cho cả 10. Recipe DEV-07 = **2** tiếp tục nằm riêng, không nhập vào pool hoặc metrics chính.

## Kiểm chứng tính toàn vẹn và chạy thực tế

- **168 tests pass**, 14 deprecation warnings từ dependencies: [test log](../../evaluation/dev10/dev03_fix_tests.log). Tests mới kiểm tra giữ nhiều candidates cùng dạng, loại dạng khác/unknown, hỏi lại khi tín hiệu mơ hồ/bất đồng, một prompt bất đồng không lật mean+gallery agreement, và không áp dụng gate image-only cho combined.
- Freeze v1 và mọi file trong bundle được verify trước/sau; manifest SHA-256 giữ **`24a9fa3ac7ed6cc744f679fcf140eb0f7af5bce05f10557481817a926fd549e4`**. Không thay nhãn, queries, query images hoặc representatives.
- Catalog giữ **19 dish text records / 16 ảnh / 14 concepts**. Không download dữ liệu/models mới hoặc rebuild index. Semantic index checksum giữ `b4b5f8b1e1e0a50d0a4a2f26b5eae39dd65d6c9b6921d2bdda73bc452139f526`; normalized-data checksum cũng giữ nguyên.
- Graph nodes đối chiếu bằng baseline và giữ nguyên; không thêm agents/model, không đổi fusion weights. Chỉ chạy local graph đến retrieval, không gọi conversational agents.
- Lượt chạy cuối lưu đầy đủ cả 20 outcomes tại [after_run/results.json](../../evaluation/dev10/dev03_fix/after_run/results.json), so sánh từng case tại [comparison.json](../../evaluation/dev10/dev03_fix/after_run/comparison.json); [run log](../../evaluation/dev10/dev03_fix_run.log). Một lỗi tên biến ở bước export của lần thử trước đã được sửa, rồi chạy lại hoàn chỉnh; baseline và freeze không bị ghi đè.

Tái lập trên cache/index hiện có, chọn run directory chưa tồn tại để giữ lịch sử:

```powershell
.\.venv\Scripts\python.exe -B scripts/freeze_dev10.py
.\.venv\Scripts\python.exe -B scripts/evaluate_frozen_dev10.py --allow-source-changes --output-dir evaluation/dev10/dev03_fix/recheck_run --baseline evaluation/dev10/frozen_run_v1/results.json
```

Kết quả hiện tại chứng minh đã loại hai lỗi cụ thể của DEV-03 mà không làm đổi chín outcomes dev còn lại. Chưa chứng minh khả năng khái quát trên 30 held-out cases; các khoảng trống evidence/confirmation của DEV-06/07/09 và unjudged variant ở DEV-05 vẫn còn nguyên, được báo riêng.
