# DEV-03–07: ảnh query và khả năng chạy trên pipeline hiện có

Ngày **14/12/2026**, đã chuẩn bị đủ 5 ảnh có giấy phép rõ ràng, độc lập với gallery hiện hành theo kiểm tra provenance, checksum, perceptual hash và đối chiếu thị giác. Cả 5 ảnh chạy được qua **ImageEmbedder CLIP thật → gallery Chroma hiện có**. **Chưa case nào chạy được đầy đủ qua app/workflow hiện tại**, vì các giao diện đó chỉ nhận text. Không đổi kiến trúc, production code, số agents, mô hình hoặc index; chi phí API trả phí **0 đồng**.

## Bộ ảnh đã chuẩn bị

| Case | Ảnh / nguồn | Giấy phép và tác giả | Evidence sẵn có / giới hạn |
| --- | --- | --- | --- |
| DEV-03 | [Ảnh local](../../evaluation/dev10/image_queries/images/dev-03.jpg); [Bánh xèo 1](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_1.jpg) | CC BY-SA 2.0; Kent Wang; 2006 | Một bánh xèo vàng chiếm phần chính, nhìn thấy mép mở, giá và rau. Nguồn xác nhận bánh xèo. |
| DEV-04 | [Ảnh local](../../evaluation/dev10/image_queries/images/dev-04.jpg); [Chicken Pho, Pho 21](https://commons.wikimedia.org/wiki/File:Chicken_Pho,_Pho_21,_Montparnasse,_Paris_001.jpg) | CC BY 2.0; Guilhem Vellut; 2017 | Source xác nhận phở gà. Tô nước dùng sáng, sợi/thịt bị hành và rau che một phần; có đặc điểm chung với phở bò/hủ tiếu trong gallery. Đây là evidence thiết kế case dễ nhầm, chưa phải tỷ lệ nhầm đã đo ở người. |
| DEV-05 | [Ảnh local](../../evaluation/dev10/image_queries/images/dev-05.jpg); [Bun Bo Hue from Huong Giang](https://commons.wikimedia.org/wiki/File:Bun-Bo-Hue-from-Huong-Giang-2011.jpg) | CC BY 3.0; Kham Tran; 2011 | Source xác nhận bún bò Huế. Tô trắng sâu, nước dùng đỏ nâu, thịt lát, rau trên mặt và đĩa rau phía sau; sợi bị che nhiều. Không suy vị/nhiệt độ từ ảnh. |
| DEV-06 | [Ảnh local](../../evaluation/dev10/image_queries/images/dev-06.jpg); [Chicken pho Vietnamese soup](https://commons.wikimedia.org/wiki/File:Chicken-pho-vietnamese-soup.JPG) | CC BY 2.0; Anonymous Cow; 2005 | Tên file/category và own-work provenance xác nhận phở gà; sợi trắng thấy rõ. Concept cần loại trong evaluation là `pho_ga`. Khác ảnh gốc với DEV-04 dù cùng concept. |
| DEV-07 | [Ảnh local](../../evaluation/dev10/image_queries/images/dev-07.jpg); [Spring rolls with peanut sauce](https://commons.wikimedia.org/wiki/File:Spring_rolls_with_peanut_sauce.jpg) | CC BY 2.0; T.Tseng; 2014 | Link nguồn Flickr ghi cuốn tôm, BBQ pork và bún. Thấy cuốn trong suốt cắt thành bốn miếng, đặt trên đĩa trắng cùng chén sốt riêng. Nhiệt độ của ảnh query và ảnh gallery vẫn unknown. |

Năm ảnh đang dùng tổng **1.220.350 bytes**, là thumbnails chiều ngang 1280px do Wikimedia cung cấp; không crop/chỉnh sửa local. [Attribution](../../evaluation/dev10/image_queries/ATTRIBUTION.md) có link giấy phép và credit từng ảnh, gồm [website tác giả Kham Tran](http://www.khamtran.com/) theo yêu cầu ghi tại nguồn. [Manifest](../../evaluation/dev10/image_queries/manifest.json) lưu Commons ID, original URL/SHA-1, revision mô tả, URL tải, kích thước, SHA-256 file tải và thay đổi kích thước.

Một ảnh bún BBQ của Andy Li (CC0) đã được tải sơ bộ rồi loại **trước embedding/ranking**, vì toppings che sợi và menu có lựa chọn bún/cơm. Ảnh này cùng metadata ban đầu giữ trong `rejected/` để audit, không thuộc 5 query cuối. Tổng dung lượng ảnh tải của cả quá trình lựa chọn là **1.575.442 bytes**, gồm ảnh bị loại; không có khoản chi trả. Không chọn lại ảnh để cải thiện kết quả model.

## Kiểm tra độc lập với gallery

- Năm query có **5 original-photo families** khác nhau; không dùng crop/augmentation cùng ảnh làm nhiều cases. DEV-04/06 khác tác giả, năm, tô, topping, bối cảnh và nguồn gốc.
- Không có Commons ID hoặc original SHA-1 trùng 16 ảnh gallery. Không có SHA-256 file tải trùng gallery hay giữa queries. Đã xác minh checksum các file gallery vẫn đúng manifest cũ.
- Chạy 63-bit DCT perceptual hash cho **80 cặp query–gallery và 10 cặp query–query**, so sánh ảnh toàn phần, center crops 90/75/50% và horizontal mirror. Mỗi cặp so sánh 8 × 8 biến thể trong bộ nhớ. Khoảng cách nhỏ nhất query–gallery **14**, query–query **20**; không có cặp chạm ngưỡng gắn cờ review ≤ 6.
- Đối chiếu source/author/date, các trường related versions tại metadata nguồn và hình ảnh tương ứng: khác bố cục/vật đựng/topping. DEV-05 cùng tác giả với ảnh phở bò 2008 trong gallery nhưng khác năm, món, source post và cách trình bày; không phải crop hay ảnh cùng cảnh.

Perceptual hash là bộ sàng lọc, không phải chứng minh toán học mọi biến đổi/ảnh cùng buổi chụp đều bị phát hiện. Kết luận độc lập dựa trên kết hợp các bằng chứng trên, trong phạm vi **gallery hiện hành**. Chi tiết: [independence_check.json](../../evaluation/dev10/image_queries/independence_check.json), [visual_review.json](../../evaluation/dev10/image_queries/visual_review.json), [metadata nguồn theo revision](../../evaluation/dev10/image_queries/commons_metadata.json).

## Kết quả component probe thật

Đầu vào bước này chỉ là pixels của 5 ảnh, không kèm tên concept, caption, source title hoặc text query. Dùng `openai/clip-vit-base-patch32` đã cache, vector chuẩn hóa 512 chiều, CPU. Embed batch 5 ảnh mất **48,40 giây** gồm tải weights local khởi đầu; query cả batch vào `dish_image` mất **0,026 giây** trong lượt đo. Đây là một lần chạy, không phải benchmark latency ổn định.

| Case | Ba concept đầu từ CLIP image → gallery | Phạm vi kết luận |
| --- | --- | --- |
| DEV-03 | Bánh xèo → Bánh cuốn nhân thịt → Cơm tấm sườn | Đọc ảnh, embed và tra gallery thành công. |
| DEV-04 | Phở gà → Bún bò Huế → Hủ tiếu Nam Vang nước | Thành phần ảnh chạy; không suy thành relevance accuracy. |
| DEV-05 | Phở bò → Bún bò Huế → Hủ tiếu Nam Vang nước | Chưa sử dụng text “ưu tiên món nước”, chưa phải combined retrieval. |
| DEV-06 | Hủ tiếu Nam Vang nước → Phở gà → Cao lầu | Chưa sử dụng yêu cầu khác món trong ảnh; raw list vẫn chứa phở gà ở vị trí 2. Không được coi là kết quả đáp ứng hard constraint. |
| DEV-07 | Gỏi cuốn tôm thịt → Bánh cuốn nhân thịt → Cơm tấm sườn | Chưa kiểm tra “bắt buộc nguội” trên list này; đứng đầu cùng concept không xác nhận phiên bản ảnh được phục vụ nguội. |

Query 16 ảnh rồi lấy ba concept khác nhau đầu tiên để trình bày, tránh đếm hai ảnh phở bò/bánh mì thành hai món. Đây là xử lý diagnostic ở script, không thay production ranking hoặc fusion. Không có labels 0/1/2/U hoặc ranking metrics cho năm cases này. Ground-truth identity dùng kiểm tra dữ liệu, không truyền vào CLIP.

Các records/query IDs không xuất hiện trong `dish_text` hoặc `dish_image`. Counts trước/sau giữ `dish_text=19`, `dish_image=16`; các collections demo khác giữ nguyên. SHA-256 semantic snapshot của toàn bộ IDs, documents, metadata, embeddings trong các collections **giống trước/sau**. Các file source/data được đối chiếu tiếp với snapshot của lượt sửa text trước. Không rebuild index.

Kiểm tra hồi quy liên quan: **11 tests pass** trong `tests/test_embeddings.py` và `tests/test_dev10_evaluation.py`; 13 deprecation warnings từ dependencies. [Log kiểm tra](../../evaluation/dev10/image_queries/checks.log). Các assertions của lượt probe cũng pass: file integrity, năm families, không trùng index, vector 512 chiều hữu hạn/chuẩn hóa, metadata cold và index semantic không đổi.

## Khả năng chạy đầy đủ từng case

| Case | Ảnh đã sẵn sàng | Trạng thái app/workflow hiện tại | Phần còn thiếu để đánh giá đúng case |
| --- | --- | --- | --- |
| DEV-03 | Có | **NOT_RUN — chưa nhận image input** | Đưa ảnh từ input đến image encoder/retrieval trong đường gọi hiện có; chốt judgments theo evidence thị giác. |
| DEV-04 | Có; identity có nguồn và đặc điểm dễ nhầm đã ghi | **NOT_RUN — chưa nhận image input** | Như DEV-03; không mặc định nhãn U chỉ vì case dễ nhầm. |
| DEV-05 | Có; text giữ nguyên | **NOT_RUN — chưa có combined input** | Truyền cả ảnh và text vào retrieval; thống nhất tiêu chí tương đồng và áp dụng soft preference món nước. |
| DEV-06 | Có; concept cần loại có mapping riêng cho evaluation | **NOT_RUN — chưa có combined input/exclusion** | Cơ chế quyết định canonical concept từ ảnh cùng xử lý chưa chắc chắn; truyền exclusion và giữ điều kiện dạng sợi. Không đưa mapping ground truth vào runtime rồi coi là nhận diện thành công. |
| DEV-07 | Có; text giữ nguyên | **NOT_RUN — chưa có combined input; còn gap evidence candidate** | Tiêu chí cách trình bày; evidence visual + nhiệt độ phục vụ trên cùng phiên bản candidate. Recipe có evidence nguội hiện chưa có ảnh gắn đúng phiên bản. |

Kiểm chứng contract từ code hiện tại:

- [create_app / handle_message](../../src/ui/chatbot.py) dùng text `gr.ChatInterface`, message đi qua `handle_message(message: str, ...)`. Chưa có uploader hoặc multimodal input.
- [RecommendationState và recommend](../../src/workflow/recommendation.py) chỉ có `query: str`; không có image/query-image field. Nhánh style agent cũng nhận records/captions, không nhận pixels query.
- [retrieve_candidates](../../src/ui/chatbot.py) và [VectorStore.search](../../src/retrieval/vector_store.py) nhận query string. `modality="image"` hiện gọi `image_embedder.embed_text(query)` để tìm trong gallery ảnh; không có nghĩa là đã nhận ảnh query.
- Có sẵn [ImageEmbedder.embed_images](../../src/embeddings/image.py), gallery embedding và Chroma vector query; chính các primitive này chạy được ở component probe. Không cần thêm model/agent để chứng minh bước này.

Đã thử bind một keyword ảnh `query_image` vào hàm retrieval công khai cho từng case; cả năm bị từ chối bởi signature trước khi thực thi, lỗi được lưu trong kết quả. Đây là kiểm chứng contract, không gọi workflow/LLM rồi tính thành một lượt đánh giá đã chạy. Không bypass bằng cách dùng caption/source identity làm text query.

Riêng DEV-07 đã query metadata điều kiện cold/room-temperature ở cả hai collections: `dish_image` có **0 records** đáp ứng; `dish_text` có đúng **recipe_profile_10**. Nhiệt độ của recipe không được chuyển sang ảnh Commons cùng concept; ảnh query cuốn cũng không tự xác nhận nhiệt độ của candidate. Vì vậy chưa đủ cơ sở chấm 2 hoặc công bố verified no-match cho toàn case có yêu cầu visual + temperature.

Các thay đổi nối input/combined và xử lý exclusion nêu trên là phần còn thiếu, **chưa được triển khai ở lượt chuẩn bị/kiểm tra này**. Tiêu chí visual similarity/presentation mới được ghi nháp bằng dạng món, vật đựng, bố cục thành phần và cách xếp trên đĩa; cần duyệt trước annotation. Không điều chỉnh rubric hoặc dùng kết quả CLIP làm nhãn.

## Artifacts và tái lập

- [prepared_cases.json](../../evaluation/dev10/image_queries/prepared_cases.json): đúng 5 cases đã duyệt, query không đổi, đường dẫn ảnh thật, checksum, evidence references và trạng thái runtime. Được ghi trước retrieval.
- [README / ảnh và quyền sử dụng](../../evaluation/dev10/image_queries/README.md), [ATTRIBUTION](../../evaluation/dev10/image_queries/ATTRIBUTION.md), manifest và source revision metadata.
- [feasibility_results.json](../../evaluation/dev10/image_queries/feasibility_results.json): vectors/model/device/timing, rankings thô, kiểm tra contract, index fingerprint/counts và source SHA-256.
- [probe.log](../../evaluation/dev10/image_queries/probe.log), script [probe_dev_image_queries.py](../../scripts/probe_dev_image_queries.py); acquisition allowlist tại [prepare_dev_image_queries.py](../../scripts/prepare_dev_image_queries.py).

Chạy từ repo, dùng `.venv` và model cache hiện có; không gọi paid API:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts/probe_dev_image_queries.py
```

Thiết kế gốc và kết quả các lượt trước được giữ nguyên, gồm placeholder trong historical `cases.json`; bộ ảnh đã điền nằm ở `image_queries/prepared_cases.json`. Không tác động 30 held-out cases. Không chạy LLM extraction/generation hay full app end-to-end. Bộ này sẵn sàng về **ảnh/provenance**, chưa phải bộ image/combined đã có relevance ground truth hoặc đã chạy đủ pipeline.
