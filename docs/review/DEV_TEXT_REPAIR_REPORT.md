# Bổ sung recipe evidence và chạy lại 5 dev cases text

Đã bổ sung evidence cho DEV-01/02/08, sửa xử lý yêu cầu dạng cuốn, nhiệt độ phục vụ và yêu cầu không thay món, rồi chạy lại đúng năm query text đã duyệt bằng MiniLM + CLIP + Chroma thật. Kết quả cuối lưu ngày **13/12/2026**, không gọi API trả phí, không đổi graph, mô hình, trọng số fusion hoặc thêm agents. Không sử dụng 30 held-out cases.

## Kết quả thực tế trước/sau

Nhãn theo rubric đã duyệt: **2** đáp ứng nhu cầu chính, hard constraints và soft preferences; **1** đáp ứng nhu cầu chính/hard constraints nhưng thiếu hoặc lệch soft preferences; **0** có evidence không phù hợp; **U** thiếu evidence cho nhu cầu chính/hard constraint. Nhãn do assistant đối chiếu nguồn, chưa phải ground truth độc lập được người dùng duyệt.

| Case và query giữ nguyên | Trước: kết quả theo thứ tự và nhãn | Sau: kết quả theo thứ tự và nhãn | Kết luận / evidence còn thiếu |
| --- | --- | --- | --- |
| DEV-01 — “Tôi muốn một món nước nóng, dạng sợi; ưu tiên vị thanh.” | Hủ tiếu Nam Vang nước **U**; Phở gà **U**; Phở bò **U** | Phở bò `recipe_profile_01` **1**; Bún bò Huế `recipe_profile_03` **1** | Hai phiên bản recipe có sợi và nước dùng nóng. **Vị thanh vẫn unknown**, là soft preference nên nhận 1, không phải U. |
| DEV-02 — “Gợi ý món dạng cuốn cho bữa ăn nhẹ; ưu tiên ăn nguội.” | Hủ tiếu Nam Vang nước **0**; Phở gà **0**; Bún riêu cua **0** | Gỏi cuốn tôm thịt `recipe_profile_10` **2** | Dạng cuốn là nhu cầu chính; bữa nhẹ/nguội là soft. Recipe nguồn xác nhận cả ba. Chỉ trả một kết quả, không bù bằng món sai dạng. |
| DEV-08 — “Chỉ đề xuất món dạng cuốn và bắt buộc được phục vụ nguội.” | Hủ tiếu Nam Vang nước **0**; Phở gà **0**; Phở bò **0** | Gỏi cuốn tôm thịt `recipe_profile_10` **2** | Đủ evidence dạng cuốn và phục vụ nhiệt độ phòng, thuộc định nghĩa “nguội” đã duyệt. Bánh cuốn vẫn thiếu nhiệt độ và bị loại khỏi kết quả bắt buộc này. |
| DEV-09 — “Tôi muốn món nước, bắt buộc được xác nhận là ít cay.” | Hủ tiếu Nam Vang nước **U**; Cao lầu **U**; Phở bò **U** | **Rỗng — abstain** | Chưa có món nước được xác nhận ít cay. Đây là **thiếu evidence**, chưa phải chứng minh mọi món đều không ít cay. |
| DEV-10 — “Tôi chỉ muốn sushi nigiri; không thay bằng món khác.” | Bánh cuốn nhân thịt **0**; Bún thịt nướng **0**; Gỏi cuốn tôm thịt **0** | **Rỗng — abstain** | **Verified no-match trong catalog 14 concepts**: không có sushi nigiri. Không thay bằng món khác hoặc gọi web fallback cho yêu cầu chỉ món này. |

Trước có 15 ứng viên: **9 nhãn 0, 6 U**. Sau có 4 ứng viên: **2 nhãn 1, 2 nhãn 2**, cùng hai lượt trả rỗng. Hai lượt rỗng được kiểm tra riêng theo lý do ở bảng; không biến thành relevance 2 hoặc gộp vào “accuracy”.

## Evidence recipe và phạm vi áp dụng

| Profile | Nguồn đã kiểm tra | Thuộc tính được hỗ trợ | Còn unknown |
| --- | --- | --- | --- |
| `recipe_profile_01` / Phở bò | [Wikibooks revision 4518483](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483), phần Serving và Procedure 4–5; kiểm tra nội dung revision qua MediaWiki API | Món nước, dạng sợi; nước dùng nóng và phục vụ ngay | Vị thanh; xác nhận ít cay |
| `recipe_profile_03` / Bún bò Huế | [CHIN-SU Kitchen Team — Bun Bo Hue](https://chinsu.com/blog/bun-bo-hue-recipe), Ingredients và Step 11: Assemble the Bowl | Bún dạng sợi, món nước; nước dùng nóng và phục vụ ngay | Vị thanh; xác nhận ít cay |
| `recipe_profile_10` / Gỏi cuốn tôm thịt | [CHIN-SU Kitchen Team — Goi Cuon](https://chinsu.com/blog/goi-cuon-recipe), phần giới thiệu, What Is Goi Cuon và serving | Cuốn tôm/thịt; phục vụ nhiệt độ phòng; phù hợp bữa nhẹ theo mô tả nguồn | Xác nhận ít cay; thông tin không được nguồn khẳng định |

Các assertions gắn với **phiên bản recipe cụ thể**, không gán cho mọi biến thể món hoặc ảnh Commons. Cả 16 records ảnh tiếp tục để serving temperature unknown. Nguồn, section, thời điểm kiểm tra và SHA-256 nội dung fetch lưu tại [profiles.json](../../data/recipe_profiles/profiles.json); quyền sử dụng và attribution giải thích tại [README recipe evidence](../../data/recipe_profiles/README.md). Chỉ lưu tóm tắt factual tự viết và dẫn nguồn; không chép bài, định lượng, hướng dẫn đầy đủ hoặc ảnh CHIN-SU.

Catalog hiện có **19 dish records / 14 concepts**: 16 photo variants đã có và 3 recipe profiles không có ảnh. Không tải thêm ảnh hoặc dataset. Ảnh và attribution Commons giữ nguyên. Đầu vào 16 records trước cập nhật được giữ tại [dishes_before_profiles.jsonl](../../data/recipe_profiles/dishes_before_profiles.jsonl).

## Nguyên nhân và thay đổi

Trước đây schema/filter chỉ biểu diễn các nhóm như cuisine, dietary, giá và địa điểm. “Dạng cuốn”, nhiệt độ, xác nhận ít cay và “chỉ món này, không thay món” nằm trong text; độ tương đồng MiniLM/CLIP vẫn có thể trả món sai dạng hoặc món khác khi catalog không có đáp án. Ngoài ra, ảnh catalog chưa có evidence nhiệt độ theo recipe scope đã duyệt.

Đã bổ sung scalar metadata vào đường index hiện có và trường preference/constraint trong schema hiện có. Bộ nhận diện các cụm VI/EN tường minh hoạt động trong cùng bước preference/retrieval, giữ ưu tiên đã cấu trúc, phân biệt “ưu tiên” với điều kiện chính, kiểm tra phủ định và lựa chọn “hoặc”. Đây là xử lý có phạm vi, không phải NLU tổng quát.

Các điều kiện bắt buộc đi qua Chroma filter và kiểm tra metadata sau fusion: chỉ nhận evidence dương; unknown không đáp ứng bắt buộc. “Nguội” chấp nhận `cold` hoặc `room_temperature`. Bữa nhẹ/vị thanh tùy chọn chỉ tác động soft ranking. Không suy “ít cay” từ `spicy=False`, màu ảnh hay danh sách nguyên liệu chưa đầy đủ.

Yêu cầu đúng một món, không substitute, dùng cơ chế đối chiếu tên/aliases sẵn có và dừng khi không có đáp án. Code production không chứa DEV IDs, đáp án kỳ vọng hoặc tên sushi hardcode. Dietary filtering và loại trùng concept vẫn giữ hiệu lực. Không đổi kiến trúc, số agents, model hoặc trọng số fusion.

Các file chính: [dish_constraints.py](../../src/retrieval/dish_constraints.py), [search.py](../../src/retrieval/search.py), [ranking.py](../../src/retrieval/ranking.py), [chatbot.py](../../src/ui/chatbot.py), [schemas.py](../../src/agents/schemas.py), [models.py](../../src/data/models.py). Script [add_recipe_evidence.py](../../scripts/add_recipe_evidence.py) kiểm tra nguồn và tạo records theo phiên bản.

## Phép chạy và kiểm chứng

- **143 tests pass**, 14 deprecation warnings; [test log](../../evaluation/dev10/repair_tests.log). Có kiểm tra phủ định, điều kiện soft/hard, nhiệt độ phòng, unknown, no-match không web fallback, dietary và trùng concept.
- Rebuild index thật mất **29,40 giây**, gồm `dish_text=19`, `dish_image=16`; các collections demo khác giữ nguyên. Lượt cuối mở lại index đã lưu và đối chiếu IDs/metadata trước khi chạy lại năm query; [run log](../../evaluation/dev10/repair_run.log).
- Kiểm tra ở process mới xác nhận **19 text records / 16 ảnh / 14 concepts**, provenance còn nguyên; [persistence log](../../evaluation/dev10/repair_persistence.log).
- Kiểm tra hồi quy tra tên: **14/14 tiếng Việt và 14/14 tiếng Anh** đúng top-1. Đây là kiểm tra tra tên, không phải độ chính xác recommendation trên held-out.
- **0 paid API calls**. Chạy retrieval thật bằng model cache local; không chạy LLM preference extraction hoặc agents sinh câu trả lời. Query đi vào production retrieval với `UserPreferences()` rỗng; chính resolver trong production xử lý constraints, không bơm đáp án từ evaluator.

Lưu đầy đủ ranking trước/sau, nhãn theo chính metadata của từng record được trả, resolved preferences, thời gian và SHA-256 source/data trong [repair/results.json](../../evaluation/dev10/repair/results.json). Evidence và judgments được lưu trước ranking: [representative_evidence.json](../../evaluation/dev10/repair/representative_evidence.json), [judgments.json](../../evaluation/dev10/repair/judgments.json). Baseline được giữ nguyên tại [before_results.json](../../evaluation/dev10/repair/before_results.json) và báo cáo cũ; không ghi đè kết quả trước sửa.

Chạy lại từ thư mục repo bằng môi trường `.venv` hiện có:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B -m pytest -q
.\.venv\Scripts\python.exe -B scripts/evaluate_dev_text_repair.py
# Chỉ kiểm tra lại trên index hiện hành, không rebuild:
.\.venv\Scripts\python.exe -B scripts/evaluate_dev_text_repair.py --reuse-index
```

## Metrics và giới hạn còn lại

DEV-02 có đủ judgments cho 14 đại diện: gỏi cuốn 2, bánh cuốn 1, 12 món khác 0. Sau sửa: **nDCG@3 = 0,8262; P@3 = 0,3333; Recall@3 = 0,5; MRR@3 = 1,0**. Bánh cuốn có dạng cuốn nhưng chưa có evidence bữa nhẹ/nhiệt độ; nó vẫn là ứng viên relevance 1, chưa vào kết quả trả về. Không tuyên bố recall hoàn hảo.

DEV-01/08/09 vẫn có U trong ma trận đại diện; không đổi U thành 0 để tính aggregate. DEV-10 có toàn bộ 14 nhãn 0 nên đánh giá abstention riêng, không tạo nDCG/Recall với mẫu số bằng 0. Không có aggregate nDCG/accuracy hợp lệ cho cả năm case, càng không cho toàn bộ 10 cases.

Evidence mới làm thay đổi judgments, đồng thời code retrieval được sửa; so sánh này là kết quả của **cả bổ sung dữ liệu lẫn sửa code**, chưa phải ablation tách hai đóng góp. Nhãn trước giữ đúng snapshot trước; nhãn sau gắn với record/version sau, không chuyển evidence recipe sang ảnh khác.

DEV-01 còn thiếu evidence “vị thanh”; DEV-09 còn thiếu xác nhận ít cay cho món nước. DEV-03–07 vẫn chưa chạy vì thiếu ảnh query thật/combined input; không thuộc năm case text được yêu cầu ở lượt này. Chưa đánh giá LLM end-to-end hoặc bộ held-out.
