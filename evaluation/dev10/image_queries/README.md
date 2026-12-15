# Ảnh query DEV-03–07

**Cập nhật pipeline:** đã nối input ảnh/combined qua graph và UI. Kết quả hiện hành ở [báo cáo pipeline](../../../docs/review/DEV_IMAGE_PIPELINE_REPORT.md) và [image_pipeline/results.json](../image_pipeline/results.json). DEV-03/04/05 có candidates, DEV-06 hỏi xác nhận identity, DEV-07 thiếu evidence cùng phiên bản. Các trường `NOT_RUN_UNSUPPORTED_IMAGE_INPUT` trong prepared cases và mô tả feasibility bên dưới là snapshot trước khi nối input; giữ để audit, không phải trạng thái runtime mới.

Đã chuẩn bị **5 ảnh thật / 5 original-photo families**, tổng **1.220.350 bytes**, lưu riêng với gallery. Đã kiểm tra nguồn, giấy phép, identity và trùng/gần trùng với 16 ảnh gallery hiện hành. Không đưa ảnh query vào catalog hoặc index.

| Case | Ảnh query | Identity dùng riêng cho evaluation | Tác giả / thời điểm nguồn | Giấy phép |
| --- | --- | --- | --- | --- |
| DEV-03, image | [Mở ảnh bánh xèo](images/dev-03.jpg) | `banh_xeo` | Kent Wang / 15-07-2006 | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| DEV-04, image | [Mở ảnh phở gà](images/dev-04.jpg) | `pho_ga` | Guilhem Vellut / 28-02-2017 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| DEV-05, combined | [Mở ảnh bún bò Huế](images/dev-05.jpg) | `bun_bo_hue` | Kham Tran / 02-01-2011 | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| DEV-06, combined | [Mở ảnh phở gà khác](images/dev-06.jpg) | `pho_ga`; concept cần loại là phở gà | Anonymous Cow / 02-03-2005 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| DEV-07, combined | [Mở ảnh gỏi cuốn tôm thịt](images/dev-07.jpg) | `goi_cuon_tom_thit` | T.Tseng / 08-08-2014 | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |

Nguồn đầy đủ, revision đã kiểm tra và credit bắt buộc ở [ATTRIBUTION.md](ATTRIBUTION.md). Ảnh giữ giấy phép riêng; CC BY-SA của DEV-03 không được thay bằng giấy phép code. Các file là thumbnail 1280px do Wikimedia tạo, không chỉnh sửa thêm tại máy. Metadata nguồn và checksum lưu tại [manifest.json](manifest.json), [commons_metadata.json](commons_metadata.json).

DEV-04 và DEV-06 cùng concept nhưng khác ảnh gốc, tác giả, năm, bối cảnh và vật đựng. Thiết kế yêu cầu 5 photo families, không yêu cầu 5 concept khác nhau. Một ảnh bún BBQ ban đầu cho DEV-06 bị loại trước retrieval vì sợi bị che và menu cho phép chọn bún hoặc cơm; thông tin audit và ảnh CC0 đó nằm trong `rejected/`, không thuộc bộ query đang dùng.

[prepared_cases.json](prepared_cases.json) giữ nguyên query/main/hard/soft của thiết kế đã duyệt, thay placeholder bằng đường dẫn ảnh thật. Identity chỉ phục vụ kiểm tra evidence/annotation, **không được đưa vào runtime như kết quả nhận diện**. [visual_review.json](visual_review.json) lưu đặc điểm nhìn thấy, evidence identity, sự khác biệt với gallery và phần còn thiếu. Chưa gán relevance 0–2/U.

Đã chạy ảnh → CLIP thật → collection `dish_image` hiện có cho cả 5 ảnh, không cấp tên món/caption/query text cho bước này. Kết quả ở [feasibility_results.json](feasibility_results.json), [probe.log](probe.log). Đây là **component probe**, chưa phải full evaluation: app, workflow và retrieval công khai hiện chỉ nhận text. Cả 5 case giữ trạng thái `NOT_RUN_UNSUPPORTED_IMAGE_INPUT` ở cấp runtime. DEV-06 còn thiếu cơ chế nhận diện/exclude concept; DEV-07 còn thiếu evidence hình thức trình bày và nhiệt độ trên cùng phiên bản candidate.

Xem [báo cáo khả năng chạy](../../../docs/review/DEV_IMAGE_QUERY_FEASIBILITY_REPORT.md) cho kết quả từng case và các phần cần nối tiếp. Tiêu chí tương đồng thị giác của DEV-05/07 vẫn là nháp để duyệt trước annotation; raw CLIP ranking không thay thế relevance judgments.

Chạy lại kiểm tra local, không tải ảnh/model hoặc rebuild index:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts/probe_dev_image_queries.py
```

Script acquisition `scripts/prepare_dev_image_queries.py metadata|download` chỉ truy cập allowlist 5 Commons file IDs; không crawl category, không tự chọn ảnh theo ranking. Không chạy lại acquisition nếu chỉ muốn kiểm tra pipeline.
