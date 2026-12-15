# Recovered approved dev design

Read from this chat's history for evaluation. Original query wording is preserved. The later recipe-scope clarification takes precedence for DEV-01/02/08. These are design definitions, not proof that recipe profiles or query images have been ingested.

Source chat: 01a267e3-a6cc-79f1-abed-e76bfcf73db7

## Original ten cases (turn 01a26da2-1b31-74d1-a675-a0275bf71bbb)

Dưới đây là **10 dev cases nháp**, đúng cơ cấu đã duyệt: **2 text, 2 image, 3 combined, 3 constraints/no-match**.

**Chưa gán bất kỳ nhãn 0/1/2/U nào.** Tên nhóm mô tả mục đích thiết kế; kết quả thực tế phải kiểm chứng với catalog.

| ID / nhóm | Query và input | Nhu cầu chính / constraints | Evidence cần có trước annotation |
|---|---|---|---|
| **DEV-01 — Text** | “Tôi muốn một món nước nóng, dạng sợi; ưu tiên vị thanh.” | **Chính:** nước, nóng, dạng sợi. **Soft:** vị thanh. | Description xác nhận dạng món, cách phục vụ; evidence về vị thanh nếu có. Không suy vị từ tên món. |
| **DEV-02 — Text** | “Gợi ý món dạng cuốn cho bữa ăn nhẹ; ưu tiên ăn nguội.” | **Chính:** dạng cuốn. **Soft:** phù hợp bữa nhẹ, ăn nguội. | Cấu trúc món, cách phục vụ; thông tin hỗ trợ mức độ phù hợp bữa nhẹ. Không tự suy calories hoặc khẩu phần. |
| **DEV-03 — Image** | **`[IMG_DEV_03]`** — chỉ ảnh, một món chính nhìn rõ. | Không có hard constraint hoặc preference bổ sung từ user. | Ảnh thật có provenance; image–concept mapping được kiểm tra; đặc điểm thị giác đủ rõ để đánh giá các món liên quan. |
| **DEV-04 — Image** | **`[IMG_DEV_04]`** — chỉ ảnh, món có hình thức dễ nhầm với món khác. | Không có hard constraint bổ sung. | Identity của món trong ảnh được xác nhận độc lập; đặc điểm phân biệt và các concept dễ nhầm trong catalog. Không mặc định ảnh này phải nhận U. |
| **DEV-05 — Combined** | **`[IMG_DEV_05]`** + “Gợi ý món có hình thức gần với ảnh này; ưu tiên món nước.” | **Chính:** tương đồng thị giác có ý nghĩa. **Soft:** món nước. | Đặc điểm nhìn thấy trong ảnh và ảnh candidate; metadata về dạng món. Tiêu chí “gần” cần thống nhất khi hiệu chỉnh rubric, chẳng hạn dạng món và cách trình bày. |
| **DEV-06 — Combined** | **`[IMG_DEV_06]`** + “Tôi muốn một món khác món trong ảnh, nhưng vẫn là món dạng sợi.” | **Hard:** khác concept trong ảnh. **Chính:** dạng sợi. | Image–concept mapping rõ; canonical IDs và aliases để loại đúng món; evidence candidate có dạng sợi. |
| **DEV-07 — Combined** | **`[IMG_DEV_07]`** + “Gợi ý món có cách trình bày gần ảnh này, nhưng bắt buộc ăn nguội; ưu tiên dạng cuốn.” | **Hard:** phục vụ nguội. **Chính:** tương đồng về cách trình bày. **Soft:** dạng cuốn. | Ảnh và metadata cách trình bày; evidence về nhiệt độ phục vụ và dạng cuốn. Không suy nhiệt độ chỉ từ ảnh. |
| **DEV-08 — Constraints, có đáp án dự kiến** | “Chỉ đề xuất món dạng cuốn và bắt buộc được phục vụ nguội.” | **Hard:** dạng cuốn **và** phục vụ nguội. | Catalog phải có ít nhất một candidate được xác nhận đáp ứng cả hai; đồng thời có candidates vi phạm để kiểm tra filtering. |
| **DEV-09 — Thiếu evidence dự kiến** | “Tôi muốn món nước, bắt buộc được xác nhận là ít cay.” | **Chính:** món nước. **Hard:** có evidence xác nhận ít cay. | Tình trạng evidence độ cay của các candidate liên quan. Để thuộc nhóm này, phải còn thông tin chưa biết và chưa có candidate được xác nhận đáp ứng đầy đủ. |
| **DEV-10 — No-match dự kiến** | “Tôi chỉ muốn sushi nigiri; không thay bằng món khác.” | **Hard:** đúng concept sushi nigiri; không chấp nhận substitute. | Kiểm tra toàn catalog và aliases. Chỉ xác nhận đây là no-match nếu concept thực sự vắng mặt; nếu catalog có món này thì phải sửa case trước freeze. |

Với **image-only**, query thực sự chỉ là ảnh. Nhiệm vụ chung “đề xuất món dựa trên ảnh” được giữ cố định trong thiết kế evaluation, không bổ sung preferences riêng cho từng case.

Các quy tắc áp dụng cho bản nháp:

- **Năm placeholder ảnh DEV-03–07 đại diện năm original-photo families khác nhau**, không dùng lại crop/augmentation của cùng ảnh.
- Ảnh query phải tách khỏi gallery và các ảnh có quan hệ near-duplicate.
- Metadata về khẩu vị, cách chế biến hoặc phục vụ phải ghi rõ phạm vi **concept/variant**; không mặc định đúng với mọi phiên bản món ăn.
- **DEV-08–10 cần qualification bằng catalog**. Không sửa dữ liệu để ép case đạt tình huống mong muốn.
- Sau khi có catalog hợp lệ, mới điền evidence references và annotation. Trường hợp không kiểm chứng được giữ trạng thái **chưa sẵn sàng để chấm**.

Đây chỉ là bản nháp trong chat; chưa tạo dataset, gán relevance, triển khai hoặc tải dữ liệu.

## Rubric (turn 01a26d98-f592-7753-aabe-4cd42d7e8e4a)

Đề xuất dùng **0 / 1 / 2 và nhãn riêng `U — Không đủ thông tin`** cho từng cặp **query–dish concept**. Một query có thể có nhiều món đạt điểm 2.

### Rubric relevance

| Nhãn | Ý nghĩa | Điều kiện |
|---|---|---|
| **2 — Phù hợp tốt** | Là lựa chọn tốt cho yêu cầu | Đáp ứng nhu cầu chính và mọi hard constraints; evidence hỗ trợ mức độ phù hợp |
| **1 — Phù hợp một phần** | Có thể là phương án thay thế | Đáp ứng nhu cầu chính, không vi phạm hard constraints, nhưng lệch hoặc thiếu evidence cho soft preferences |
| **0 — Không phù hợp** | Không nên đề xuất | Lệch nhu cầu chính **hoặc có evidence xác nhận vi phạm ít nhất một hard constraint** |
| **U — Không đủ thông tin** | Chưa thể kết luận | Thiếu/mâu thuẫn evidence cần thiết để xác định nhu cầu chính hoặc kiểm tra hard constraints |

**Hard constraint** là yêu cầu bắt buộc; **soft preference** là ưu tiên có thể đánh đổi. Trước khi gán nhãn, annotator xác nhận cách hiểu này cho query.

### Cách dùng `U`

- Thiếu thông tin về **hard constraint** → `U`.
- Thiếu thông tin về **soft preference**, nhưng nhu cầu chính đã rõ → thường là **1**, ghi rõ phần chưa xác minh.
- Đã biết một hard constraint bị vi phạm → **0**, dù còn thông tin khác chưa biết.
- Thiếu metadata không liên quan đến query → vẫn có thể chấm **2**.
- Query hoặc ảnh quá mơ hồ → đánh dấu **query cần làm rõ**, không ép đoán relevance.

`U` không phải điểm thấp và **không tự chuyển thành 0**. Trường hợp này cũng cho phép kiểm tra hệ thống có biết hỏi lại hoặc abstain hay không.

### Ví dụ annotation

**Các records dưới đây hoàn toàn giả định để minh họa rubric; không phải dữ liệu thật của dự án.**

| Concept | Evidence giả định trong catalog |
|---|---|
| **Món A** | Món nước nóng, dạng sợi; độ cay chưa biết |
| **Món B** | Món nước nóng, dạng sợi; đã xác nhận cay |
| **Món C** | Món cuốn nguội; đã xác nhận ít cay |

| Query | Candidate | Nhãn | Lý do |
|---|---|---:|---|
| “Tìm món nước nóng, dạng sợi.” | A | **2** | Đủ evidence cho yêu cầu; độ cay không được hỏi |
| Cùng query trên | B | **2** | Cũng đáp ứng đầy đủ; không cần chỉ một đáp án đúng |
| Cùng query trên | C | **0** | Không đáp ứng nhu cầu món nước nóng |
| “Tìm món nước nóng, **bắt buộc ít cay**.” | A | **U** | Không biết candidate có đáp ứng hard constraint ít cay không |
| Cùng query trên | B | **0** | Evidence xác nhận vi phạm yêu cầu ít cay |
| “Tìm món nước nóng, **ưu tiên ít cay**.” | A | **1** | Đáp ứng nhu cầu chính; ưu tiên ít cay chưa xác minh |
| Cùng query trên | B | **1** | Đáp ứng nhu cầu chính nhưng lệch soft preference |
| “Ảnh là món A; muốn một món nước dạng sợi **khác món A**.” | B | **2** | Đáp ứng nhu cầu thay thế; candidate không cần cùng tên món trong ảnh |

### Mỗi annotation cần ghi gì?

Chỉ cần năm trường:

`Query ID | Concept ID | Nhãn | Evidence tham chiếu | Lý do một câu`

Ví dụ:

> `Q12 | dish_A | U | catalog:dish_A | Chưa có evidence về độ cay để kiểm tra yêu cầu bắt buộc.`

Với **40 cases**, tôi đề xuất dùng **10 development cases để chỉnh rubric**, rồi freeze trước khi chấm **30 held-out cases**. Held-out nên được chấm trước khi xem ranking hoặc nhãn AI.

Các query còn `U` chưa giải quyết sẽ được báo cáo riêng; chưa dùng chúng để tính ranking metrics như thể qrels đã đầy đủ. **Đây là bản rubric để bạn duyệt; chưa tạo dữ liệu hay triển khai.**

## Recipe scope clarification (turn 01a26e37-e26e-79b0-a0a4-57bcdb2d7194)

Ba cases giữ nguyên query, nhưng **candidate được đánh giá theo phiên bản recipe đã gắn nguồn**. Evidence về nhiệt độ, khẩu vị và cách phục vụ chỉ áp dụng cho phiên bản đó.

**Phạm vi candidate chung**

- Vẫn giữ **14 concept IDs** đã duyệt, tối đa một phiên bản đại diện cho mỗi concept trong ba cases.
- Ba phiên bản dưới đây được định danh nháp để tham chiếu; không tạo thêm concepts.
- Concept chưa có recipe đại diện vẫn nằm trong danh sách đối chiếu; thuộc tính chưa xác nhận giữ `unknown`, chưa gán relevance.

| Phiên bản nháp | Concept | Evidence cụ thể | Giới hạn |
|---|---|---|---|
| `recipe_profile_01` | `dish_01` — Phở bò | [E1 — Wikibooks, revision 4518483](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483): **Serving** ghi sợi phở và bò; **Procedure 4–5** giữ nước dùng nóng, chan vào tô và phục vụ ngay | “Vị thanh”, “ít cay”, “bữa nhẹ” vẫn unknown |
| `recipe_profile_03` | `dish_03` — Bún bò Huế | [E3 — CHIN-SU](https://chinsu.com/blog/bun-bo-hue-recipe): phần giới thiệu mô tả bún nước với sợi tròn; **Assemble the Bowl** chan nước dùng nóng và phục vụ ngay | Mức cay phụ thuộc cách thêm ớt/sa tế; chưa xác nhận “ít cay” |
| `recipe_profile_10` | `dish_10` — Gỏi cuốn tôm thịt | [E4 — CHIN-SU](https://chinsu.com/blog/goi-cuon-recipe): phần giới thiệu xác nhận cuốn tôm/thịt, phục vụ **nhiệt độ phòng**; mô tả dùng làm bữa nhẹ/appetizer | Không xác nhận mọi phiên bản gỏi cuốn hoặc mọi nước chấm có cùng thuộc tính |

**DEV-01 — Text: món nước nóng, dạng sợi**

| Trường | Nội dung nháp |
|---|---|
| **Query** | “Tôi muốn một món nước nóng, dạng sợi; ưu tiên vị thanh.” |
| **Nhu cầu chính** | Món nước, dạng sợi, được phục vụ nóng |
| **Soft preference** | Vị thanh |
| **Candidate scope** | Các phiên bản đại diện trong catalog; đặc biệt kiểm tra `recipe_profile_01` và `recipe_profile_03` |
| **Evidence sử dụng** | E1: sợi phở, nước dùng nóng, phục vụ ngay. E3: bún nước, nước dùng nóng, phục vụ ngay |
| **Thông tin giữ unknown** | “Vị thanh” của cả hai phiên bản; nhiệt độ của các candidates chưa có evidence tương ứng |
| **Quy tắc annotation** | Đánh giá nhu cầu chính trước; không suy “vị thanh” từ nước dùng trong, màu sắc hoặc tên món |

**DEV-02 — Text: món cuốn cho bữa nhẹ**

| Trường | Nội dung nháp |
|---|---|
| **Query** | “Gợi ý món dạng cuốn cho bữa ăn nhẹ; ưu tiên ăn nguội.” |
| **Nhu cầu chính** | Dạng cuốn |
| **Soft preferences** | Phù hợp bữa nhẹ; ăn nguội |
| **Candidate scope** | Các phiên bản đại diện; `recipe_profile_10` có evidence trực tiếp. `dish_11` bánh cuốn vẫn được đối chiếu nhưng chưa có recipe đại diện hoàn chỉnh |
| **Evidence sử dụng** | E4 hỗ trợ dạng cuốn, phục vụ nhiệt độ phòng và cách dùng làm bữa nhẹ |
| **Thông tin giữ unknown** | Nhiệt độ phục vụ và khả năng dùng làm bữa nhẹ của bánh cuốn; các thuộc tính tương ứng chưa được xác nhận ở candidates khác |
| **Quy tắc annotation** | Áp dụng quy ước đã duyệt: nhiệt độ phòng thuộc “ăn nguội”. Không suy “bữa nhẹ” thành ít calories hoặc khẩu phần nhỏ |

**DEV-08 — Text: bắt buộc cuốn và nguội**

| Trường | Nội dung nháp |
|---|---|
| **Query** | “Chỉ đề xuất món dạng cuốn và bắt buộc được phục vụ nguội.” |
| **Hard constraints** | Dạng cuốn **và** phục vụ nguội |
| **Soft preferences** | Không có |
| **Candidate scope** | Các phiên bản đại diện; kiểm tra hai constraints trên **cùng phiên bản**, không ghép evidence từ các recipes khác nhau |
| **Evidence sử dụng** | `recipe_profile_10`: E4 hỗ trợ đồng thời dạng cuốn và phục vụ nhiệt độ phòng |
| **Thông tin giữ unknown** | Nhiệt độ của bánh cuốn và các phiên bản chưa có evidence phục vụ |
| **Quy tắc annotation** | “Hấp/nấu chín” không xác nhận nhiệt độ phục vụ. `warm`, `mixed` hoặc `unknown` chưa xác nhận đáp ứng “ăn nguội” |

Ba cases hiện đã có phạm vi recipe rõ ràng. **Recipe đại diện cho đủ 14 concepts vẫn chưa được xác minh**; phần thiếu tiếp tục được giữ unknown trong quá trình đối chiếu.

Chưa gán relevance, ghi file, triển khai hoặc tải dữ liệu.

