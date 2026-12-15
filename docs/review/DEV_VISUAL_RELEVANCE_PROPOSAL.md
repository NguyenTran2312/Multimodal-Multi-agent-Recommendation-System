# Đề xuất evidence và relevance DEV-03–07 — chờ duyệt

Đã bổ sung evidence **mô tả trình bày trong cùng nguồn recipe** cho DEV-07 và soạn **70 nhãn nháp cho 5 × 14 cặp**. Chưa freeze nhãn, chưa thay qrels chính thức, catalog, index, source production hoặc kiến trúc/agents. Chi phí API trả phí **0 đồng**; chưa chạy lại ranking hay tính metrics theo các nhãn nháp này.

Điểm chưa thể tuyên bố hoàn tất: chưa có ảnh có quyền sử dụng rõ ràng, được kiểm chứng là cùng phiên bản recipe có evidence nguội, để đưa vào nhánh ảnh của DEV-07. Vì vậy nhãn đề xuất trên **gallery hiện hành** vẫn giữ U cho hai món cuốn liên quan. Có thêm một đề xuất nhãn 2 riêng cho recipe gỏi cuốn, với điều kiện duyệt phạm vi evidence bằng mô tả nguồn; không gán nhãn đó sang ảnh Commons.

## Evidence DEV-07 đã bổ sung và giới hạn

| Candidate / phạm vi | Evidence hiện có | Kết luận đề xuất |
| --- | --- | --- |
| `commons:26890179`, ảnh gỏi cuốn gallery hiện có | Có ảnh, identity tôm/thịt và cách xếp cuốn trên đĩa với sốt riêng; nguồn ảnh gốc chưa xác nhận nhiệt độ của phần ăn này | **U**, không suy nhiệt độ từ tên summer/cold roll hoặc từ recipe khác |
| `commons:35190579`, ảnh bánh cuốn gallery | Có các phần bánh cuốn trên đĩa; nhiệt độ chưa được nguồn xác nhận | **U** cho DEV-07 |
| `recipe_profile_10`, tùy chọn phục vụ **cuốn sẵn** | Cùng [nguồn CHIN-SU](https://chinsu.com/blog/goi-cuon-recipe) mô tả cuốn thành trụ, tôm gần lớp ngoài, có thể cắt đôi cuốn dài, sốt ở bát riêng; recipe xác nhận phục vụ nhiệt độ phòng | **2 có điều kiện**, chỉ nếu duyệt cách dùng mô tả trình bày và tùy chọn cuốn sẵn của recipe làm candidate đại diện. Không phải nhãn của ảnh Commons |

Evidence source-scoped được lưu ở [dev07_recipe_evidence.json](../../evaluation/dev10/visual_proposal/dev07_recipe_evidence.json), gồm section, thời điểm kiểm tra, SHA-256 nội dung fetch và các assertions factual tự viết. Không chép hướng dẫn, định lượng hoặc ảnh bài viết. URL ảnh minh họa nguồn được ghi để tham chiếu; pixels chưa được kiểm chứng bằng công cụ hiển thị và quyền tái phân phối chưa được thiết lập. Không tải hoặc index ảnh đó.

**Khuyến nghị cho lần duyệt này:** giữ bộ nhãn chính theo 14 ảnh gallery hiện hành, gồm hai U ở DEV-07. Giữ recipe nhãn 2 là đề xuất riêng để anh chọn phạm vi, chưa dùng nó làm positive qrel của phép đo image retrieval. Nhánh production vẫn yêu cầu evidence trên cùng phiên bản có ảnh; lượt bổ sung này không bỏ điều kiện đó để làm case thành công.

## Đơn vị và quy tắc chung

- Mỗi concept dùng **một photo variant cố định** trong cả năm cases: ảnh đầu tiên của concept trong `manifest14.json`. Với phở bò chọn `commons:3516663`; bánh mì chọn `commons:86440425`. Đây là nhãn cho các representatives cụ thể, không tự áp dụng cho mọi ảnh/recipe cùng concept.
- Đối chiếu pixels query với pixels candidate; nguồn của đúng ảnh được dùng để xác nhận phần bị che hoặc identity khi nguồn đủ cụ thể. Field suy ra từ tên concept không được coi là evidence độc lập.
- Đọc nhu cầu chính và hard constraints trước. Vi phạm đã biết → **0**; thiếu evidence cần thiết → **U**. Chỉ khi nhu cầu chính và hard constraints đã được hỗ trợ mới xét soft preferences.
- **2:** đủ nhu cầu chính/hard và không thiếu hoặc lệch soft. **1:** nhu cầu chính/hard đủ nhưng soft thiếu/lệch. Không tự tạo soft preferences cho image-only; DEV-03/04 không bắt buộc phải có nhãn 1.
- Plate giống nhau, cùng màu, background, góc chụp hay rau trang trí riêng lẻ không đủ để gọi là tương đồng có ý nghĩa. Điểm CLIP và thứ hạng retrieval không phải evidence relevance. Nhiệt độ, vị, độ cay/allergens không suy từ pixels.
- Cùng tên concept không tự nhận 2; khác concept cũng không tự nhận 0. Riêng DEV-06 có hard constraint loại đúng concept của ảnh.

Các tiêu chí này là đề xuất hiệu chỉnh cho dev, chưa phải quy tắc đã được anh duyệt. Assistant đã thấy ranking của các lượt dev trước nên **không gọi đây là annotation độc lập/blind**. Bảng bao phủ cả 14 concepts; không dùng 30 held-out cases.

## Tiêu chí thị giác cụ thể theo case

| Case | Nhu cầu chính cần có evidence | Chi tiết hỗ trợ / soft | Không tự thêm |
| --- | --- | --- | --- |
| **DEV-03**, ảnh bánh xèo | Cấu trúc bánh mỏng gập, có vỏ và phần nhân; trình bày dạng bánh trên đĩa với rau | Mặt bánh vàng, mép mở/nhân lộ, rau đặt bên cạnh hỗ trợ đối chiếu; không đòi khớp chính xác góc chụp hoặc loại nhân | Không mặc định yêu cầu đúng mọi nguyên liệu của ảnh; không coi bất kỳ món có đĩa/rau là gần |
| **DEV-04**, ảnh phở gà dễ nhầm | Hình thức **tô sợi với lượng nước dùng bao quanh thành phần**, topping thịt và rau/hành; source của variant có thể hỗ trợ sợi bị che | Cấu trúc tô nước/sợi và vị trí topping là chính; màu nước dùng/loại thịt chỉ hỗ trợ. Khác species vẫn có thể gần về thị giác | Không tự biến image-only thành yêu cầu “phải đúng phở gà”. Không tự chấm U vì case được thiết kế dễ nhầm |
| **DEV-05**, ảnh bún bò Huế + text | Món sợi trong tô/đĩa sâu, thịt/topping và rau xếp trên/quanh phần sợi; bố cục thực phẩm đủ gần | **Món nước là soft**, nên món sợi ít nước/khô vẫn có thể đáp ứng nhu cầu chính rồi nhận 1. Không đưa lượng nước thành hard filter |
| **DEV-06**, ảnh phở gà + text | Candidate là món dạng sợi và **khác `pho_ga`** | Không cần giống màu, bố cục hoặc là món nước. Sợi trong nhân của món cuốn không biến món cuốn thành món dạng sợi | Không dùng concept gần nhất từ CLIP làm identity chắc chắn; không tự thêm yêu cầu tương đồng thị giác |
| **DEV-07**, ảnh gỏi cuốn + text | Các phần thực phẩm dạng cuộn/gói thành nhóm trên đĩa, thay vì tô sợi hoặc bánh mì/cơm/bánh xèo nguyên chiếc; kiểm tra nhiệt độ trên chính variant | Sốt riêng và wrapper/nhân lộ hỗ trợ. **Nguội là hard** và gồm nhiệt độ phòng; **dạng cuốn là soft** trong text. Cấu trúc cuộn trong nhu cầu presentation xuất phát từ ảnh, không đổi field soft thành hard text constraint | Không đòi cùng số miếng, đĩa tròn/chữ nhật hoặc cùng nước chấm. Không lấy “đã nấu/hấp” làm nhiệt độ phục vụ |

Chỉ xác nhận đáp ứng khi có evidence cho các đặc điểm chính của cả query và candidate. Nếu một phần cần thiết bị che và nguồn cùng variant không bổ sung được, dùng U. Không lấy độ giống một chi tiết phụ để bỏ qua khác biệt rõ về cấu trúc thực phẩm.

## Bảng 70 nhãn đề xuất trên gallery hiện hành

| Concept | DEV-03 | DEV-04 | DEV-05 | DEV-06 | DEV-07 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Phở bò | 0 | 2 | 2 | 2 | 0 |
| Phở gà | 0 | 2 | 2 | 0 | 0 |
| Bún bò Huế | 0 | 2 | 2 | 2 | 0 |
| Bún riêu cua | 0 | 2 | 2 | 2 | 0 |
| Hủ tiếu Nam Vang nước | 0 | 2 | 2 | 2 | 0 |
| Mì Quảng | 0 | 0 | 1 | 2 | 0 |
| Cao lầu | 0 | 0 | 1 | 2 | 0 |
| Bún chả | 0 | U | U | U | 0 |
| Bún thịt nướng | 0 | 0 | 1 | 2 | 0 |
| Gỏi cuốn tôm thịt | 0 | 0 | 0 | 0 | U |
| Bánh cuốn nhân thịt | 0 | 0 | 0 | 0 | U |
| Bánh xèo | 2 | 0 | 0 | 0 | 0 |
| Cơm tấm sườn | 0 | 0 | 0 | 0 | 0 |
| Bánh mì kẹp | 0 | 0 | 0 | 0 | 0 |

Phân bố nháp: **44 nhãn 0, 18 nhãn 2, 3 nhãn 1, 5 U**. Đây là số lượng judgments, không phải hiệu năng hệ thống. Chưa tính precision, recall, nDCG hay aggregate trên bảng chưa duyệt.

### Những quyết định cần chú ý khi duyệt

1. **Phở bò ở DEV-04 nhận 2:** query chỉ là ảnh, không nói chỉ nhận đúng món gốc; hai variant có hình thức tô sợi/nước/thịt/rau phù hợp tiêu chí chính. Nếu anh muốn nhiệm vụ exact dish identification thì đó là thay đổi objective, cần duyệt riêng thay vì âm thầm chấm các concept khác thành 0.
2. **Mì Quảng/Cao lầu ở DEV-05 nhận 1:** hình thức sợi/topping trong tô đủ gần; classification món nước vẫn unknown cho variants này. Bún thịt nướng nhận 1 vì đáp ứng phần thị giác nhưng không đáp ứng ưu tiên món nước. Không biến unknown soft thành U.
3. **Bún chả có ba U:** nguồn ảnh ghi [phần thịt nướng của bún chả](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ch%E1%BA%A3.jpg), ảnh hiện chỉ cho thấy bát thịt/sốt. Chưa xác nhận phần sợi của variant đó. Không dùng field `dish_form=noodle_dish` đã suy ra trước làm nguồn độc lập để tự chấm 2. Đây là cờ evidence mới, chưa sửa production metadata khi chưa duyệt.
4. **Phở gà ở DEV-06 nhận 0:** mapping query được nguồn xác nhận là phở gà, nên vi phạm hard “khác món”. Annotator có evidence identity; runtime vẫn cần xác nhận vì nearest CLIP đang sai. Trạng thái runtime `needs_clarification` không tự biến mọi nhãn candidate thành U.
5. **Hai U ở DEV-07 vẫn giữ:** cấu trúc roll/presentation liên quan đã có evidence; hard temperature thiếu. Các món khác nhận 0 vì khác cấu trúc chính dù nhiệt độ cũng chưa biết. Riêng recipe gỏi cuốn có đề xuất 2 có điều kiện ở phần evidence, không nhập vào ma trận này.

## Các phần cần anh duyệt

**Khuyến nghị:** duyệt tiêu chí theo từng case ở trên và bảng 70 nhãn theo 14 photo representatives; giữ các U cho đến khi có evidence cùng variant. Với recipe gỏi cuốn, chỉ duyệt nó là **candidate bổ sung có evidence bằng mô tả nguồn** nếu anh chấp nhận phạm vi đó; chưa dùng nó thay thế positive image candidate hoặc tính metric. Không đổi nguồn ảnh query, query text hoặc rubric tổng quát.

Nếu duyệt xong, các decisions sẽ được freeze trước lượt đánh giá tiếp theo. Không cần sửa kiến trúc hay thêm agents để lưu qrels/evidence; việc khép gap image candidate của DEV-07 vẫn cần ảnh được phép dùng và gắn đúng phiên bản có evidence phục vụ nguội.

## Artifacts để kiểm tra

- [candidate_evidence.json](../../evaluation/dev10/visual_proposal/candidate_evidence.json): đúng representative ID/path/SHA-256/source và feature notes cho cả 14 concepts.
- [proposed_judgments.json](../../evaluation/dev10/visual_proposal/proposed_judgments.json): 70 nhãn nháp, mỗi nhãn có lý do và evidence refs; `DRAFT_NOT_APPROVED_NOT_FROZEN`.
- [dev07_recipe_evidence.json](../../evaluation/dev10/visual_proposal/dev07_recipe_evidence.json): evidence source-scoped mới và đề xuất recipe nhãn 2 tách riêng.
- [Bảng ảnh gallery dùng đối chiếu](../../evaluation/dev10/visual_proposal/gallery_review.jpg); các ảnh giữ giấy phép/attribution tương ứng tại [manifest gallery](../../data/pilot_commons/manifest14.json) và [ATTRIBUTION14.md](../../data/pilot_commons/ATTRIBUTION14.md). Contact sheet chỉ thu nhỏ và gắn concept labels để review, không thêm ảnh training/index.
- [Ảnh query và attribution](../../evaluation/dev10/image_queries/README.md). Không tải thêm ảnh nguồn chưa rõ quyền sử dụng.

Đây là đề xuất annotation do assistant, có chủ quan và cần anh duyệt; không phải human ground truth đã hoàn tất hoặc kết quả held-out. Production source/data và index không thay đổi trong lượt chuẩn bị evidence/nhãn này.
