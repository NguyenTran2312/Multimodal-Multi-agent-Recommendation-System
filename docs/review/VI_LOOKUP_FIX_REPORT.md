# Sửa bốn truy vấn tên món tiếng Việt — trước/sau

Đã chạy lại bằng MiniLM, CLIP và Chroma thật trên cùng 16 records / 14 concepts, cùng index có sẵn. **VI top-1: 10/14 → 14/14; EN: 14/14 → 14/14.** Chi phí dịch vụ **0 đồng**; không gọi OpenAI/Tavily, không tải thêm dữ liệu/model, không rebuild index. Giữ nguyên graph, agents, models và trọng số fusion/ranking.

## Nguyên nhân đo được

Trước khi sửa, đã chạy live lại 34 fixtures và lưu [snapshot trước](../../data/pilot_commons/vi_lookup_before.json), gồm source reranker cũ và điểm từng kênh của bốn lỗi. Kênh **text đứng đầu đúng cả bốn món**. Kênh CLIP text-to-image đều đặt hủ tiếu Nam Vang ở đầu cho các query này. Sau min-max riêng từng kênh rồi cộng với trọng số 1:1, ảnh xếp cao sai ở CLIP đẩy đáp án đúng xuống dưới.

Reranker lúc đó không nhận query trong nhánh dish; `dish_terms` chỉ được tạo cho nhánh restaurant, nên `ranking_components.dish=0` dù người dùng gõ đúng tên món. Điểm cuối vì vậy chỉ phản ánh semantic fusion khi không có preferences/reviews.

Ví dụ `Món Cơm tấm sườn`: text distance của cơm tấm **1,040443**, tốt hơn hủ tiếu **1,631025**. Sau chuẩn hóa, text scores là **1,000000** và **0,356317**; CLIP scores lần lượt **0,109135** và **1,000000**. Fusion thành **1,109135** so với **1,356317**, nên hủ tiếu thắng. Bằng chứng model card local cũng giới hạn phạm vi ngôn ngữ: MiniLM khai báo `language: en`; CLIP nêu chưa được huấn luyện/đánh giá có chủ đích ngoài tiếng Anh. Quan sát này không chứng minh mọi query VI đều lỗi.

## Thay đổi

Trong [ranking.py](../../src/retrieval/ranking.py), bổ sung nhận diện **tên đầy đủ** từ `name/name_vi/name_en` của các dish candidates đã đủ điều kiện. Tên khớp đưa thành phần dish hiện có từ 0 lên 1, tương đương **+0,20 điểm** theo `DISH_WEIGHT` cũ. Semantic score và tất cả weights giữ nguyên; không hardcode bốn concept hay IDs. Test có cả một tên món mới ngoài catalog.

Nhánh dish trong [chatbot.py](../../src/ui/chatbot.py) truyền query vào reranker. Router chuẩn hóa Unicode NFC để query tiếng Việt dạng decomposed đi đúng nhánh. Matching xử lý case/whitespace/punctuation, hỗ trợ framing trung tính `món/món ăn/dish`, và fallback bỏ dấu chỉ khi tên xác định duy nhất một concept trong pool. Nó chỉ đọc các trường tên, không lấy tên xuất hiện trong description/scope như bằng chứng identity.

Không kích hoạt tín hiệu này cho tên chưa đầy đủ, query mô tả, phủ định, so sánh hoặc thay thế. Khi bỏ dấu gây trùng tên giữa hai concepts, không chọn tùy tiện. Dietary filtering và strict postcheck vẫn chạy trước tín hiệu tên; nó không phục hồi món đã bị loại. Dedup theo concept tiếp tục chạy trước giới hạn top-3.

## Kết quả paired trên dữ liệu giữ nguyên

| Query | Top-1 trước | Top-1 sau | Điểm đáp án đúng trước → sau |
| --- | --- | --- | --- |
| Món Bún chả | Bún riêu cua | **Bún chả** | 0,482463 → 0,682463 |
| Món Bún thịt nướng | Hủ tiếu Nam Vang nước | **Bún thịt nướng** | 0,404484 → 0,604484 |
| Món Gỏi cuốn tôm thịt | Hủ tiếu Nam Vang nước | **Gỏi cuốn tôm thịt** | 0,464597 → 0,664597 |
| Món Cơm tấm sườn | Hủ tiếu Nam Vang nước | **Cơm tấm sườn** | 0,408877 → 0,608877 |

- Cả 14 queries tên VI đúng top-1; 14 queries EN tiếp tục đúng top-1. Đây là kiểm tra identity lookup trên catalog, không phải accuracy của 40 cases hay truy vấn held-out.
- Cùng 34 fixtures trước/sau: top-3 không trùng concept; soft vegetarian tiếp tục chỉ trả bánh mì chưa rõ nhân dạng relaxed/unverified; 5 hard-constraint cases vẫn rỗng đúng dự kiến.
- Thêm 3 live variants: chữ hoa/khoảng trắng/dấu câu, tên bỏ dấu và Unicode NFD đều tìm đúng món tương ứng.
- Thêm 4 live controls với tên một phần/phủ định/so sánh/tương tự: không có name-match signal; IDs và scores giống khi tắt riêng tín hiệu mới. Điều này xác nhận không tăng điểm vì chứa tên, **không chứng minh pipeline đã hiểu đầy đủ phủ định hay quan hệ tương tự**.
- Live query tên bún chả kèm strict vegetarian trả rỗng; name signal không vượt qua dietary constraint.
- **106 tests passed**, 14 deprecation warnings; gồm 22 test instances mới cho generic name lookup, Unicode, tên mới, ambiguous accent folding, partial/negative queries, dietary và dedup. `git diff --check` đạt.

Không đổi normalized input: SHA-256 nằm trong cả snapshot trước và [comparison](../../data/pilot_commons/vi_lookup_comparison.json). Index vẫn có 8/8 restaurant vectors, 8/8 recipe vectors, 16/16 dish vectors và 0 review vectors. Cả trước và sau đều dùng retrieval thật, preferences là fixtures cấu trúc nhập sẵn; không mô phỏng model embeddings hay chạy sinh câu trả lời LLM.

## Tái hiện và giới hạn

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts\compare_vi_lookup.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

[Comparison đầy đủ](../../data/pilot_commons/vi_lookup_comparison.json), [log trước](../../data/pilot_commons/vi_lookup_before.log), [log sau](../../data/pilot_commons/vi_lookup_after.log), [log tests](../../data/pilot_commons/vi_lookup_tests.log). Các source hashes của bản sửa nằm trong comparison; báo cáo/run 14 concepts trước đó được giữ làm lịch sử.

Bản sửa phục hồi tín hiệu tên rõ ràng trong reranker, chưa biến MiniLM/CLIP thành model hiểu tiếng Việt tổng quát. Paraphrase, tên chưa có trong catalog, typos, tên miền/biến thể khác, phủ định và tương tự vẫn cần đánh giá riêng. Khớp tên chỉ xét candidate pool đã truy hồi; với catalog lớn hơn, item nằm ngoài pool sẽ không được bổ sung bởi bước này. Trọng số +0,20 cũng không đảm bảo áp đảo mọi chênh lệch semantic có thể có trong dữ liệu tương lai. Không suy ra chất lượng tổng quát từ 14 name lookups.
