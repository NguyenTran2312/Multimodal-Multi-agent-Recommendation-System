# Pilot 14 concepts — kết quả thực tế 13/12/2026

Đã bổ sung dữ liệu phủ **đúng 14 concepts đã duyệt**, sửa dietary và gợi ý trùng món trong pipeline hiện có, rồi chạy lại mô hình thật. **Chi phí dịch vụ: 0 đồng; không gọi OpenAI/Tavily.** Không đổi model, workflow graph, trọng số fusion/ranking hay số lượng agents.

| Hạng mục | Kết quả cuối cùng |
| --- | --- |
| Dữ liệu | 16 ảnh / 16 records / 14 concepts; 19.760.001 bytes (~19,76 MB) |
| Quyền sử dụng | Từng file có author, source, license/rights, checksum và modification notice; 1 ảnh có bản tuyên bố PD-self của tác giả được lưu theo revision |
| Tests | **84 passed**, 14 deprecation warnings; 2,65 giây |
| Build index lần cuối | **36,24 giây**, sau khi weights đã được cache; không bao gồm thời gian acquisition/setup |
| Mô hình | MiniLM thật 384 chiều trên GPU; CLIP thật 512 chiều trên CPU |
| Collections | restaurants_text/image: 8/8; recipes_text/image: 8/8; dish_text/image: **16/16**; review_text: 0; tổng **64 vectors** |
| Đọc lại từ ổ đĩa | Tiến trình mới thấy đúng 16 IDs, đủ 14 concepts ở mỗi dish channel, còn đủ nguồn/license/author |
| Dietary | Loại món đã xác nhận không phù hợp; unknown không được gắn exact; hard constraints không nhận unknown |
| Trùng món | Top-3 không lặp concept trong **34 cases kiểm tra chính** |
| Tra tên món top-1 | **VI: 10/14; EN: 14/14**; kiểm tra tích hợp, không phải held-out relevance evaluation |
| Image self-retrieval | 16/16 ảnh tìm lại chính nó ở top-1; không dùng làm generalization accuracy |

## Dữ liệu và evidence

[Catalog và aliases/scopes](../../data/pilot_commons/catalog14.json), [manifest](../../data/pilot_commons/manifest14.json), [attribution từng ảnh](../../data/pilot_commons/ATTRIBUTION14.md), [ghi nhận kiểm tra trực quan](../../data/pilot_commons/visual_review14.json).

| Concept | Số ảnh | Commons page ID | License/rights |
| --- | --- | --- | --- |
| Phở bò | 2 | 3516663, 130623310 | CC BY 3.0; CC0 |
| Phở gà | 1 | 76066247 | CC BY-SA 4.0 |
| Bún bò Huế | 1 | 95980795 | CC BY-SA 4.0 |
| Bún riêu cua | 1 | 10730598 | CC BY-SA 2.0 |
| Hủ tiếu Nam Vang nước | 1 | 89820376 | Public domain, PD-self; own-work/revision evidence đã lưu |
| Mì Quảng | 1 | 119843025 | CC BY-SA 4.0 |
| Cao lầu | 1 | 10823964 | CC BY-SA 2.0 |
| Bún chả | 1 | 10730767 | CC BY-SA 2.0 |
| Bún thịt nướng | 1 | 17065497 | CC BY-SA 3.0 |
| Gỏi cuốn tôm thịt | 1 | 26890179 | CC BY-SA 2.0 |
| Bánh cuốn nhân thịt | 1 | 35190579 | CC BY-SA 2.0 |
| Bánh xèo | 1 | 149678602 | CC BY-SA 4.0, Wikimedia 960px thumbnail |
| Cơm tấm sườn | 1 | 4277475 | CC BY-SA 2.0, Wikimedia 960px thumbnail |
| Bánh mì kẹp | 2 | 86440425, 146364392 | CC BY-SA 2.0; CC BY 4.0 |

Đã xem cả 12 ảnh bổ sung và giữ 4 ảnh cũ đã kiểm tra. Gỏi cuốn có mô tả nguồn xác nhận cả tôm và thịt; bánh cuốn có mô tả nhân thịt. Ảnh hủ tiếu có nước dùng nhìn thấy rõ, không dùng ảnh hủ tiếu khô. Ảnh bún chả tập trung vào thịt trong bát nước chấm; bún nằm ngoài khung hình. Các search results như char siu bao, món lá lốt và PDF không đúng phạm vi đã bị loại.

14 file gốc được đối chiếu size/SHA-1 nguồn. Hai file thumbnail được lấy từ URL do imageinfo API trả về, kiểm tra kích thước 960px và lưu hash file local riêng cùng SHA-1 bản gốc. Chuyển sang thumbnail sau phản hồi 429 theo [hướng dẫn Wikimedia](https://www.mediawiki.org/wiki/Common_thumbnail_sizes); resize được ghi rõ trong attribution, giữ license tương ứng.

Các record giữ ingredient assertions dạng **partial**, `ingredients_complete=false`, cùng evidence từng thuộc tính. Có **15 variants vegetarian=false** dựa trên thành phần động vật được nguồn xác nhận; hủ tiếu có thêm kiểm tra trực quan phần giò/thịt có xương. Một bánh mì chưa rõ nhân giữ **vegetarian=unknown**. Không có món được xác nhận vegetarian=true/vegan=true. Không suy ra đầy đủ nguyên liệu, dị ứng, giá, địa điểm nhà hàng hay nhiệt độ phục vụ từ ảnh. Nhãn false chỉ áp dụng cho variant trong ảnh, không phủ định mọi biến thể của concept.

## Sửa lỗi trong code hiện có

- Dietary: bổ sung vào soft ranking; loại explicit conflicts. Unknown được giữ làm soft fallback với `match_type=relaxed`, `dietary_unknown` và cảnh báo hiển thị bắt buộc. Strict dietary cần bằng chứng dương tính cho **tất cả** restrictions, hỗ trợ boolean metadata và legacy dietary tags. Normalizer metadata giữ được nhiều tags dưới dạng scalar flags; không suy ra suitability từ danh sách nguyên liệu thiếu. Có postcheck để nhãn legacy mâu thuẫn không lọt qua bộ lọc.
- Trùng món: gom các dish candidates theo canonical `concept_id` **trước** khi giới hạn top-3; giữ ảnh đại diện xếp hạng tốt nhất. Không gộp hai nhà hàng khác URL hoặc hai recipes khác nhau chỉ vì chung concept.
- Giữ nguyên kiến trúc: builder, Chroma, MiniLM, CLIP, fusion weights, graph và agents tiếp tục dùng như cũ. Thay đổi nằm ở metadata/filter/ranking/selection/hiển thị cảnh báo và tests.

Ví dụ thực tế với `Món phở bò`: trước bước dedup, top-3 concept là **phở bò → hủ tiếu → phở bò**; sau dedup là **phở bò → hủ tiếu → phở gà**. Với banh mi, hai ảnh bánh mì trước đây chiếm hai vị trí; sau dedup chỉ còn một đại diện. Điều này kiểm chứng loại trùng, không chứng minh rằng mọi alternative trong top-3 đều có relevance cao.

## Dietary và chất lượng truy hồi

`Món chay, ưu tiên vegetarian food` trước đây trả phở bò dạng exact. Sau sửa, không còn món đã biết có thành phần động vật; chỉ còn `commons:146364392` (bánh mì chưa rõ nhân), được đánh dấu **relaxed / vegetarian unverified**. Đây là fallback chưa xác minh, không phải gợi ý đã xác nhận món chay.

Các yêu cầu bắt buộc vegetarian, vegan, vegetarian + gluten-free đều trả **0 candidates**, phù hợp với việc catalog chưa có bằng chứng dương tính. Ràng buộc cuisine Japanese và location Hà Nội cũng trả rỗng. Kết quả location rỗng phản ánh thiếu metadata khớp, không phải bằng chứng món không tồn tại ở Hà Nội. Unit/integration tests có fixtures verified-positive để kiểm tra bộ lọc không loại nhầm mọi ứng viên; fixtures này không được đưa vào catalog thật.

Bốn truy vấn tiếng Việt sai top-1 trong cả hai lần chạy:

| Truy vấn | Top-1 quan sát được |
| --- | --- |
| Món Bún chả | Bún riêu cua |
| Món Bún thịt nướng | Hủ tiếu Nam Vang nước |
| Món Gỏi cuốn tôm thịt | Hủ tiếu Nam Vang nước |
| Món Cơm tấm sườn | Hủ tiếu Nam Vang nước |

Đây là hạn chế truy hồi VI còn tồn tại. Không đổi model, thêm exact-name booster hay chỉnh weights để làm đẹp kết quả. Chưa đánh giá bộ 10 dev + 30 held-out, chưa gán relevance 0–2/U. Dataset chỉ có một ảnh cho phần lớn concepts; chưa kiểm chứng khả năng tổng quát hóa. UI vẫn text-only, lịch sử chat/LLM generation nằm ngoài lần chạy này.

## Tái hiện và artifacts

Tại checkout `Recommendation System/repo`, nhánh `codex/pilot-commons-0vnd`, base commit `a16c6794ba306538aab2a6d97fb1d082ebb6b4b6`:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts\run_catalog14.py
.\.venv\Scripts\python.exe -B scripts\run_catalog14.py --verify-persistence
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

Lần đầu build 77,15 giây; sau bổ sung normalizer cho legacy multi-tags và chạy lại toàn bộ, lần cuối 36,24 giây với weights đã cache. Query-name diagnostics lần cuối mất khoảng 0,042–0,144 giây/query. Thời gian chỉ là quan sát trên máy hiện tại, không phải benchmark tải nhiều người dùng.

[Kết quả đầy đủ và source hashes](../../data/pilot_commons/run_results14.json), [log chạy cuối](../../data/pilot_commons/run14.log), [persistence bằng tiến trình mới](../../data/pilot_commons/persistence14.json), [log 84 tests](../../data/pilot_commons/pytest14.log), [hướng dẫn dataset/môi trường](../../data/pilot_commons/README.md).

Venv hiện còn tái sử dụng thư viện nặng từ FinAgent bằng `.pth` đọc; không cài/thay dependencies trong FinAgent. Dữ liệu nhà hàng/recipe demo gốc được index riêng và chưa có provenance được xác minh bởi đợt này. Hai báo cáo audit/design ở workspace cha và artifacts kết quả pilot 4 ảnh trước đó được giữ lại.
