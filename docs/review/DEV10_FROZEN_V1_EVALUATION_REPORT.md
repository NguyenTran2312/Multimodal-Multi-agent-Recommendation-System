# Đánh giá đủ 10 dev cases — frozen v1

Đã freeze tiêu chí thị giác và **70 nhãn DEV-03–07 được người dùng duyệt**, giữ recipe DEV-07 = 2 tách riêng, rồi chạy đủ 10 cases bằng graph/retrieval local thật ngày **14/12/2026**. Kết quả chính: **6 case có ranking, 1 case cần xác nhận, 2 case abstain vì thiếu evidence, 1 case abstain vì verified no-match trong catalog**. Chi phí trả phí **0 đồng**. Không sửa production source, kiến trúc/agents, catalog hoặc index.

## Freeze và phạm vi nhãn

Freeze lúc **09:26:04 giờ Việt Nam**, trước lượt chạy mới; manifest SHA-256:

`24a9fa3ac7ed6cc744f679fcf140eb0f7af5bce05f10557481817a926fd549e4`

- [qrels_visual.json](../../evaluation/dev10/frozen_v1/qrels_visual.json): đúng 70 nhãn đã duyệt, gắn với 14 photo representatives cố định. Phân bố giữ **44 nhãn 0, 18 nhãn 2, 3 nhãn 1, 5 U**.
- [qrels_text.json](../../evaluation/dev10/frozen_v1/qrels_text.json): cố định thêm 70 nhãn text theo evidence và rubric từ lượt trước, giữ rõ provenance assistant; không tuyên bố 70 nhãn text cũng vừa được người dùng duyệt. Ba recipe representatives cho phở bò, bún bò Huế và gỏi cuốn được dùng theo scope text đã thống nhất.
- Tổng nhãn chính cho 10 × 14 cặp: **96 nhãn 0, 20 nhãn 2, 6 nhãn 1, 18 U**.
- [separate_recipe_label.json](../../evaluation/dev10/frozen_v1/separate_recipe_label.json): DEV-07 / `recipe_profile_10` = **2**, phạm vi mô tả trình bày của recipe và tùy chọn cuốn sẵn; **không nằm trong 140 nhãn chính hoặc metrics**. Không chuyển label này sang ảnh Commons. Recipe này vẫn là candidate text hợp lệ riêng ở DEV-02/08.
- [manifest](../../evaluation/dev10/frozen_v1/manifest.json), [cases](../../evaluation/dev10/frozen_v1/cases.json), [candidate pools](../../evaluation/dev10/frozen_v1/candidate_pools.json) và snapshots nguồn lưu version/checksum. Query text không đổi, ảnh query đúng checksum đã duyệt, không cấp xác nhận identity cho DEV-06 trong lượt chính.

Script freeze kiểm tra checksum và không ghi đè bundle khi chạy lại. Muốn thay evidence/nhãn sau này phải tạo version mới. Các nhãn dev đã chịu ảnh hưởng của việc biết ranking trước đây; việc người dùng duyệt/freeze không biến chúng thành independent blind annotation hoặc held-out ground truth.

## Protocol và phép chạy

**Lượt chính — frozen representatives:** giới hạn candidate IDs trước Chroma query theo đúng 14 representatives đã freeze cho từng case. Đây là filter chỉ đọc ở evaluator, dùng các collections/model embeddings hiện có; không tạo index mới, không thay production code, không lọc kết quả rồi chấm như một ranking nguyên gốc. Cả hai kênh được giới hạn cùng candidate pool; recipe text-only không được ghép với ảnh khác variant.

**Lượt phụ — full gallery diagnostic:** chạy lại cả 10 cases trên nguyên gallery **19 records text / 16 ảnh**, không mask representative IDs. Ảnh khác cùng concept chưa có nhãn đúng version sẽ được đánh dấu `UNJUDGED_VARIANT`, không lấy nhãn đại diện hoặc ép thành U/0. Hai lượt được lưu tách riêng trong results JSON; metrics bên dưới chỉ thuộc lượt chính.

Cả hai lượt dùng cùng hàm build graph và production retrieval, model MiniLM/CLIP cache local, Chroma thật. Graph vẫn giữ bảy nodes nghiệp vụ và được dừng sau `retrieve` bằng `interrupt_after`; callbacks agents bị chặn trong evaluator. Không chạy OpenAI/Tavily, không sinh kết quả agent giả, không dùng nhãn để rerank, không bổ sung preferences ngoài parser production. Đây là đánh giá retrieval/orchestration đến retrieval, chưa phải đánh giá conversational generation end-to-end.

## Kết quả chính từng case

| Case | Kết quả theo thứ tự và nhãn | Kết luận |
| --- | --- | --- |
| **DEV-01** | Phở bò recipe **1** → Bún bò Huế recipe **1** | Đủ nước nóng/sợi; “vị thanh” vẫn unknown soft. Trong pool còn 5 U vì thiếu evidence nhu cầu chính/nhiệt độ ở các representatives khác. |
| **DEV-02** | Gỏi cuốn recipe **2** | Trả một món phù hợp; không bù top-3 bằng món sai dạng. Bánh cuốn relevance 1 chưa được trả. |
| **DEV-03** | Bánh xèo **2** → Bánh cuốn **0** → Cơm tấm sườn **0** | Top-1 đúng; hai gợi ý tiếp theo không đáp ứng tiêu chí thị giác đã duyệt. Đây là lỗi chất lượng retrieval còn lại. |
| **DEV-04** | Phở gà **2** → Bún bò Huế **2** → Hủ tiếu Nam Vang **2** | Ba ứng viên trả về có nhãn 2; trong pool vẫn có bún chả U, nên không coi toàn bộ qrels đã đầy đủ. |
| **DEV-05** | Hủ tiếu Nam Vang **2** → Bún bò Huế **2** → Phở bò **2** | Đúng representatives đã freeze; các kết quả có evidence món nước. Pool vẫn có bún chả U. |
| **DEV-06** | **Cần xác nhận; không trả candidates** | Không có calibrated image identity classifier. Nearest CLIP là hủ tiếu dù nguồn query xác nhận phở gà; không dùng nearest làm identity chắc chắn cho hard exclusion. |
| **DEV-07** | **Abstain — thiếu evidence bắt buộc** | Hai roll photo representatives có hình thức liên quan nhưng nhiệt độ unknown. Recipe nhãn 2 đã được giữ ngoài pool chính theo yêu cầu. |
| **DEV-08** | Gỏi cuốn recipe **2** | Đủ cuốn + nhiệt độ phòng trong cùng recipe. Bánh cuốn photo vẫn U về nhiệt độ. |
| **DEV-09** | **Abstain — thiếu xác nhận ít cay** | Chưa có positive evidence xác nhận ít cay cho món nước liên quan. Không kết luận tất cả đều cay. |
| **DEV-10** | **Abstain — verified no-match** | Cả 14 concepts/aliases không có sushi nigiri; không substitute. Kết luận giới hạn trong catalog đóng hiện hành. |

Tổng 13 ứng viên trả về ở lượt chính: **9 nhãn 2, 2 nhãn 1, 2 nhãn 0; không có U được trả**. Đây là mô tả output, không phải accuracy của toàn bộ 10 cases. Nhãn U vẫn tồn tại trong pool nên không được bỏ qua khi tính ranking metrics.

### DEV-06 cần xác nhận gì?

Runtime hỏi người dùng xác nhận đúng món trong ảnh trước khi loại canonical concept. Việc duyệt qrels không được đưa vào input của case gốc như một câu trả lời xác nhận mới.

Đã chạy **confirmation control riêng** với `pho_ga` được evaluator cung cấp: Hủ tiếu Nam Vang **2** → Phở bò **2** → Cao lầu **2**; không còn phở gà và đều là món dạng sợi. Control này chỉ kiểm chứng nhánh loại concept, **không cộng thành case thứ 11, không tính vào metrics, không coi là nhận diện tự động hoặc phản hồi thật của người dùng**.

## Tất cả U trong bộ freeze

| Case | Representative còn U | Evidence thiếu |
| --- | --- | --- |
| DEV-01 | Phở gà; Bún riêu cua; Hủ tiếu Nam Vang; Mì Quảng; Cao lầu — **5 U** | Nhu cầu chính/nhiệt độ nóng chưa đủ evidence cùng version; Mì Quảng/Cao lầu còn ranh giới classification món nước |
| DEV-04 | Bún chả — **1 U** | Nguồn/ảnh chỉ xác nhận phần thịt/chả, chưa xác nhận phần sợi cho pictured variant |
| DEV-05 | Bún chả — **1 U** | Như trên |
| DEV-06 | Bún chả — **1 U** | Candidate khác phở gà nhưng chưa đủ evidence phần sợi của variant; không phải uncertainty về identity của query trong annotation |
| DEV-07 | Gỏi cuốn photo; Bánh cuốn photo — **2 U** | Nhiệt độ phục vụ unknown trên chính hai photo variants |
| DEV-08 | Bánh cuốn photo — **1 U** | Nhiệt độ phục vụ unknown |
| DEV-09 | Phở bò; Phở gà; Bún bò Huế; Bún riêu cua; Hủ tiếu Nam Vang; Mì Quảng; Cao lầu — **7 U** | Thiếu xác nhận ít cay; các điều kiện chính khác chưa đủ ở một số variants |

Tổng **18 U**; DEV-02/03/10 không có U trong qrels chính. U không quy đổi thành 0. Thiếu soft “vị thanh” của hai recipe trả về ở DEV-01 tạo nhãn 1, không tạo U.

## Metrics hợp lệ và giới hạn

Chỉ DEV-02/03 có đủ qrels, positive relevance và ranking hoàn tất để tính trọn bộ metrics theo policy hiện có:

| Case | nDCG@3 | P@3 | Recall@3 | MRR@3 |
| --- | ---: | ---: | ---: | ---: |
| DEV-02 | 0,8262 | 0,3333 | 0,5000 | 1,0000 |
| DEV-03 | 1,0000 | 0,3333 | 1,0000 | 1,0000 |

Relevance 1/2 được tính là positive cho P/Recall/MRR; nDCG dùng gain `2^label − 1`. P@3 luôn chia cho 3, kể cả khi chỉ trả một ứng viên. DEV-03 có nDCG=1 do positive duy nhất nằm ở hạng 1, nhưng P@3 chỉ 1/3 vì hạng 2–3 là 0; không diễn giải nó thành ba gợi ý đều đúng.

Các cases có U không tính metric bằng cách biến U thành 0. DEV-06 cần xác nhận nên chưa có ranking hoàn tất. DEV-10 không có positive qrels nên đánh giá abstention riêng, không chia cho mẫu số 0. **Không có aggregate accuracy/nDCG hợp lệ cho toàn bộ 10 cases** và không lấy average hai case dễ tính rồi gọi đó là điểm của cả bộ.

## Lượt full gallery và variant chưa có nhãn

Các kết quả giống lượt chính về tên món/trạng thái, nhưng DEV-05 trả ảnh phở bò `commons:130623310`, trong khi representative đã freeze là `commons:3516663`. Ứng viên đó có **label null / `UNJUDGED_VARIANT`**, không phải U đã duyệt. Không chuyển nhãn 2 giữa hai ảnh và không gán nhãn mới sau khi xem ranking.

Lượt full gallery có 13 ứng viên: **8 nhãn 2, 2 nhãn 1, 2 nhãn 0, 1 unjudged variant**. Muốn dùng nó cho đánh giá version-specific đầy đủ cần duyệt nhãn của variant bổ sung trong version qrels tiếp theo. Điều này không sửa bundle v1 và không cản việc báo đủ 10 outcomes thực tế.

## Kiểm chứng và artifacts

- **162 tests pass**, 14 deprecation warnings từ dependencies: [test log](../../evaluation/dev10/frozen_run_v1_tests.log). Tests mới kiểm tra freeze không ghi đè/tamper detection, filter pool trước ranking, không chuyển nhãn giữa variants, U ở trong/ngoài top-3, clarification khác ranking rỗng và trường hợp không có positive qrels.
- Source production và normalized data khớp checksum trong freeze trước/sau chạy. Semantic index checksum giữ `b4b5f8b1e1e0a50d0a4a2f26b5eae39dd65d6c9b6921d2bdda73bc452139f526`; không rebuild, không thêm query assets, counts giữ 19 text / 16 ảnh.
- [Kết quả đầy đủ](../../evaluation/dev10/frozen_run_v1/results.json): cả hai lượt, candidates/scores/labels, U theo case, resolved preferences, reasons abstain/clarification, metrics và control riêng.
- [Runtime inputs](../../evaluation/dev10/frozen_run_v1/runtime_inputs.json): query/ảnh/checksum và `confirmed_image_concept=null` cho cả mười lượt chính; không chứa relevance labels cấp cho model.
- [Run log](../../evaluation/dev10/frozen_run_v1.log), [freeze script](../../scripts/freeze_dev10.py), [evaluator](../../scripts/evaluate_frozen_dev10.py), [protocol helpers](../../evaluation/dev10/frozen_evaluation.py). Không dùng held-out cases, không sửa architecture hoặc thêm agents.

Tái lập từ repo với cache và `.venv` hiện có:

```powershell
# Chỉ verify nếu frozen_v1 đã tồn tại; không ghi đè nhãn:
.\.venv\Scripts\python.exe -B scripts/freeze_dev10.py
# Chạy hai protocols trên cùng index local, không gọi API trả phí:
.\.venv\Scripts\python.exe -B scripts/evaluate_frozen_dev10.py
```

Bước tiếp theo có căn cứ từ lượt đánh giá là sửa hai gợi ý không phù hợp ở DEV-03; xử lý xác nhận identity DEV-06; bổ sung evidence cùng version cho các U và nhãn của variant phở bò bổ sung nếu đánh giá full gallery. Không chỉnh nhãn v1 để che lỗi retrieval. Chưa kiểm chứng chất lượng agents sinh câu trả lời hoặc bộ 30 held-out.
