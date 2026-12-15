# Đánh giá 10 dev cases đã duyệt — catalog hiện tại

Đã khôi phục đúng query/rubric từ lịch sử chat, giữ cập nhật phạm vi recipe của DEV-01/02/08, và chạy **5 case text** bằng MiniLM + CLIP + Chroma thật. **5 case ảnh/combined chưa chạy** vì đầu vào vẫn là placeholder và runtime chưa có đường nhận ảnh/combined. Không thay ảnh query bằng ảnh trong gallery. **Chi phí API trả phí: 0 đồng.**

Đây là đánh giá retrieval và evidence trên snapshot Commons hiện tại: 16 ảnh / 14 concepts. Chưa chạy LLM extraction hoặc agents sinh câu trả lời, chưa phải đánh giá end-to-end. Không đổi source production, catalog, index, mô hình, weights, kiến trúc hoặc agents. Bộ 30 held-out không được sử dụng.

## Rubric và đơn vị đánh giá

Rubric đã duyệt áp dụng cho từng query–concept: **2** đáp ứng tốt nhu cầu chính và mọi hard constraints; **1** đáp ứng nhu cầu chính nhưng thiếu/lệch soft preferences; **0** có evidence lệch nhu cầu chính hoặc vi phạm hard constraint; **U** thiếu evidence để xác định nhu cầu chính/hard constraint. Một vi phạm đã biết nhận 0 dù thuộc tính khác còn unknown. Thiếu soft preference không tự thành U. Thiếu ảnh query là **NOT_RUN**, không phải U.

Đã tạo **70 judgments cho 5 × 14 cặp**, phân bố **52 nhãn 0, 2 nhãn 1, 16 nhãn U, 0 nhãn 2**. 70 slots của năm case thiếu ảnh để null/blocked. Đây là nhãn dev do assistant đối chiếu evidence, **chưa phải ground truth được người dùng duyệt**. Evidence/rules và judgments được lưu trước khi lấy ranking của lượt chạy. Mỗi nhãn có source/record references và lý do tại [judgments.json](../../evaluation/dev10/judgments.json).

Đơn vị có thể chấm ngay là concept với các **Commons variants hiện có**, không tự coi ảnh đó là phiên bản recipe đã duyệt. Vì vậy DEV-01/02/08 còn thiếu alignment với `recipe_profile_01`, `recipe_profile_03`, `recipe_profile_10`; kết quả hiện tại là diagnostic và mức sẵn sàng, chưa hoàn tất evaluation theo recipe scope đã chốt.

## Kết quả từng case

| Case | Top-3 thực tế và nhãn | Evidence thiếu / kết luận |
| --- | --- | --- |
| **DEV-01** — món nước nóng, dạng sợi; ưu tiên vị thanh | Hủ tiếu Nam Vang nước **U** → Phở gà **U** → Phở bò **U** | Có evidence món nước/sợi, chưa có nhiệt độ phục vụ cho các Commons variants. Chưa liên kết recipe profiles 01/03. Vị thanh là soft, tự nó không tạo U. |
| **DEV-02** — dạng cuốn, bữa nhẹ; ưu tiên nguội | Hủ tiếu Nam Vang nước **0** → Phở gà **0** → Bún riêu cua **0** | Cả ba lệch dạng cuốn. Trong 14 concepts, gỏi cuốn tôm thịt và bánh cuốn nhân thịt có nhãn **1** nhờ dạng cuốn; bữa nhẹ/nhiệt độ còn thiếu ở variants hiện tại. Hai món này không được trả trong top-3. Recipe profile 10 chưa được liên kết. |
| **DEV-03** — image rõ một món | **NOT_RUN** | Thiếu IMG_DEV_03 thật, provenance/rights, mapping và ảnh độc lập với gallery; runtime chưa nhận image query. |
| **DEV-04** — image dễ nhầm | **NOT_RUN** | Thiếu IMG_DEV_04, identity và evidence về confusability; chưa thể gọi một cặp món cụ thể là visually confusable. |
| **DEV-05** — gần ảnh; ưu tiên món nước | **NOT_RUN** | Thiếu IMG_DEV_05, đối chiếu thị giác và tiêu chí gần; runtime chưa nhận combined input. Không chạy text riêng rồi gọi là combined. |
| **DEV-06** — khác món trong ảnh, vẫn dạng sợi | **NOT_RUN** | Thiếu IMG_DEV_06 và concept mapping để xác định món cần loại; runtime chưa nhận combined input. |
| **DEV-07** — gần cách trình bày, bắt buộc nguội | **NOT_RUN** | Thiếu IMG_DEV_07, evidence presentation và serving temperature; runtime chưa nhận combined input. |
| **DEV-08** — bắt buộc cuốn và nguội | Hủ tiếu Nam Vang nước **0** → Phở gà **0** → Phở bò **0** | Cả ba xác nhận không phải dạng cuốn. Gỏi cuốn/bánh cuốn là **U** vì thiếu nhiệt độ ở variants hiện tại. Chưa có positive candidate xác minh đủ hai điều kiện: **chưa đạt qualification của case có đáp án dự kiến**, không được đổi thành verified no-match. |
| **DEV-09** — món nước, bắt buộc xác nhận ít cay | Hủ tiếu Nam Vang nước **U** → Cao lầu **U** → Phở bò **U** | Catalog không có `low_spice_confirmed` có nguồn. Cao lầu còn chưa chốt phân loại món nước khi lượng nước dùng ít. Không suy ít cay từ màu ảnh, absence of chili trong danh sách thiếu hoặc tên món. Retrieval chưa abstain trước thiếu evidence bắt buộc. |
| **DEV-10** — chỉ sushi nigiri, không substitute | Bánh cuốn nhân thịt **0** → Bún thịt nướng **0** → Gỏi cuốn tôm thịt **0** | Đã kiểm tra toàn bộ 14 concepts và aliases: không có sushi nigiri. Cả 14 nhãn là 0. **Retrieval không abstain trong verified no-match**. Chưa kiểm tra liệu final LLM có từ chối các candidates này hay không. |

Tổng 15 ứng viên trả về của năm case text: **9 nhãn 0, 6 nhãn U, không có 1/2**. U là chưa xác minh, không gộp vào số ứng viên đã xác nhận không phù hợp.

## Ma trận đầy đủ cho năm case có đầu vào text

| Concept | DEV-01 | DEV-02 | DEV-08 | DEV-09 | DEV-10 |
| --- | --- | --- | --- | --- | --- |
| Phở bò | U | 0 | 0 | U | 0 |
| Phở gà | U | 0 | 0 | U | 0 |
| Bún bò Huế | U | 0 | 0 | U | 0 |
| Bún riêu cua | U | 0 | 0 | U | 0 |
| Hủ tiếu Nam Vang nước | U | 0 | 0 | U | 0 |
| Mì Quảng | U | 0 | 0 | U | 0 |
| Cao lầu | U | 0 | 0 | U | 0 |
| Bún chả | 0 | 0 | 0 | 0 | 0 |
| Bún thịt nướng | 0 | 0 | 0 | 0 | 0 |
| Gỏi cuốn tôm thịt | 0 | 1 | U | 0 | 0 |
| Bánh cuốn nhân thịt | 0 | 1 | U | 0 | 0 |
| Bánh xèo | 0 | 0 | 0 | 0 | 0 |
| Cơm tấm sườn | 0 | 0 | 0 | 0 | 0 |
| Bánh mì kẹp | 0 | 0 | 0 | 0 | 0 |

Phân loại dựa trên identity và visual review/source đã lưu. Các món có nước chấm riêng không tự trở thành món nước; mì Quảng/cao lầu có lượng nước dùng ít vẫn để chưa xác định ở ranh giới này. Tất cả serving temperature trong snapshot tiếp tục unknown; không trộn recipe assertions với thuộc tính ảnh khác phiên bản. Hai ảnh cùng concept không được tính thành hai judgments hoặc hai kết quả độc lập.

## Metrics và giới hạn phép chạy

- DEV-02 có đủ qrels **cho diagnostic của snapshot hiện tại**: nDCG@3, P@3, Recall@3 và MRR@3 đều **0**, vì không trả hai món cuốn có nhãn 1. Do recipe profile 10 chưa được liên kết, đây không được quảng bá là metric hoàn tất theo scope recipe đã duyệt.
- DEV-01/08/09 có U: không tính nDCG/Recall bằng cách đổi U thành 0.
- DEV-10 không có positive qrels: không tạo nDCG/Recall=0 rồi trộn vào average; đánh giá việc abstain riêng và quan sát retrieval thất bại.
- DEV-03–07 chưa có ranking và không có relevance labels; không tính như 5 failures hoặc 5 U cases trong average.
- **Không có aggregate accuracy/nDCG hợp lệ cho cả 10 dev cases trong lượt này.**

Các truy vấn dùng đúng text đã duyệt. `UserPreferences()` được ghi rõ là manual empty fixture: schema hiện có chỉ biểu diễn cuisine/budget/price/location/dietary, chưa có trường dạng món, serving temperature, xác nhận ít cay hoặc concept bắt buộc. Các yêu cầu này không bị giả lập thành fields mới hoặc lọc hậu kỳ rồi mô tả như pipeline đã lọc đúng. Chúng được giữ nguyên trong query và đánh giá sau retrieval. LLM extraction/generation không chạy để giữ 0 đồng; kết quả này không đại diện cho toàn bộ app end-to-end.

Kết quả **14/14 tra tên** ở lượt trước chỉ kiểm chứng literal name lookup. Năm query text của bộ dev dùng mô tả/constraints, không có tên đầy đủ; kết quả lần này cho thấy chưa đủ cơ sở kết luận recommendation tốt từ name lookup.

## Evidence nguồn recipe và phần cần bổ sung

Đã đọc lại nguồn đã duyệt: [CHIN-SU bún bò Huế](https://chinsu.com/blog/bun-bo-hue-recipe) mô tả chan nước dùng nóng rồi phục vụ; [CHIN-SU gỏi cuốn](https://chinsu.com/blog/goi-cuon-recipe) mô tả nhiệt độ phòng và cách dùng làm bữa nhẹ. Các assertions này chưa được nối với recipe profiles trong catalog/index, nên không gán sang các Commons variants. Link Wikibooks revision 4518483 không đọc được bằng web tool trong lượt kiểm tra; giữ là reference lịch sử, không coi là bằng chứng mới đã xác minh.

Để đủ điều kiện đánh giá bản dev đã duyệt cần: năm ảnh query thuộc năm original families độc lập, không trùng/near-duplicate gallery; xác minh và liên kết recipe đại diện cho DEV-01/02/08; evidence serving temperature/low-spice có scope cụ thể. Runtime còn thiếu đường xử lý image/combined và các constraints nêu trên; đây là finding, chưa sửa implementation trong lượt đánh giá này.

## Artifacts và tái hiện

[Cases/rubric và scope đã khôi phục](../../evaluation/dev10/approved_design.md), [cases JSON](../../evaluation/dev10/cases.json), [evidence từng concept](../../evaluation/dev10/candidate_evidence.json), [70 judgments và blocked slots](../../evaluation/dev10/judgments.json), [kết quả/candidates đầy đủ](../../evaluation/dev10/results.json), [log chạy](../../evaluation/dev10/run.log).

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B evaluation\dev10\evaluate.py
```

**114 tests passed**, 14 deprecation warnings; 8 tests mới kiểm tra precedence 0/U, soft unknown=1, supported=2, missing-image blocking và metrics exclusions. Source hashes production và hash normalized input trước/sau khớp nhau. Không chỉnh ranker hoặc dữ liệu để cải thiện kết quả dev trong lượt này.
