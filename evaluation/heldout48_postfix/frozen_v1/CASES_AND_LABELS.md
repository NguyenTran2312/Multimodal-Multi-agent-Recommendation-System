# PF48 — 48 cases và nhãn đề xuất để duyệt

**DRAFT, chưa freeze/chạy.** 24 Việt / 24 Anh. Nhãn do assistant đề xuất; cần người dùng duyệt, không phải independent gold. [Protocol](PROTOCOL.md).

## 20 ranking cases: câu hỏi và positive labels

Mỗi case có đủ 14 judgments trong qrels_proposed.json. Concept không liệt kê trong cột positive được đề xuất 0 theo identity/form, không theo missing facts. Grade 1 là lựa chọn được chấp nhận nhưng kém ưu tiên hơn; không có U dự kiến trong primary 20 cases.

| ID / nhóm | Câu hỏi nguyên văn | Positive labels |
|---|---|---|
| PF48-01 / R01-filled-bread | Bữa này tôi tìm loại ổ bánh mì được xẻ ra để kẹp nhân thịt heo, thay vì món đựng trong tô. | banh_mi_kep=2 |
| PF48-02 / R01-filled-bread | For this meal, suggest the pork-filled baguette format: a split bread roll holding the filling rather than a bowl meal. | banh_mi_kep=2 |
| PF48-03 / R02-steamed-rice-sheets | Tôi muốn những lá bánh gạo mỏng hấp chín, cuộn quanh phần nhân thịt băm; hãy tìm đúng kiểu món ấy. | banh_cuon_nhan_thit=2 |
| PF48-04 / R02-steamed-rice-sheets | Which option has steamed sheets of rice batter rolled around minced pork? That preparation is what I am looking for. | banh_cuon_nhan_thit=2 |
| PF48-05 / R03-rice-paper-rolls | Tìm phần cuốn bằng bánh tráng có thể nhìn thấy tôm và thịt heo qua lớp vỏ, không phải bánh gạo hấp có nhân băm. | goi_cuon_tom_thit=2 |
| PF48-06 / R03-rice-paper-rolls | I am after the rice-paper rolls with shrimp and pork visible through the wrapper, rather than steamed minced-meat rice sheets. | goi_cuon_tom_thit=2 |
| PF48-07 / R04-folded-pancake | Hãy gợi ý kiểu bánh mặn được gấp đôi, có nhân bên trong; tôi muốn bánh xèo thay cho các loại cuốn. | banh_xeo=2 |
| PF48-08 / R04-folded-pancake | My choice is the folded savory pancake called banh xeo, with the filling inside the fold; a roll is not the format I mean. | banh_xeo=2 |
| PF48-09 / R05-rice-and-chop | Tôi muốn đĩa cơm tấm có miếng sườn heo làm phần chính, ăn theo kiểu cơm và thức ăn đặt cạnh nhau. | com_tam_suon=2 |
| PF48-10 / R05-rice-and-chop | Please find the broken-rice plate served with a pork chop alongside the rice; that rice-and-chop combination is the meal I mean. | com_tam_suon=2 |
| PF48-11 / R06-two-portable-formats | Bánh mì kẹp hoặc gỏi cuốn tôm thịt đều hợp ý tôi cho bữa này; nếu chọn được thì xếp bánh mì lên trước. | banh_mi_kep=2; goi_cuon_tom_thit=1 |
| PF48-12 / R06-two-portable-formats | Either a banh mi sandwich or shrimp-and-pork summer rolls would work for my meal; I lean toward the sandwich when both are available. | banh_mi_kep=2; goi_cuon_tom_thit=1 |
| PF48-13 / R07-chicken-pho-identity | Trong các món đang có, hãy tìm món mang tên phở gà cho tôi; tôi đang chọn món theo đúng tên này. | pho_ga=2 |
| PF48-14 / R07-chicken-pho-identity | Among the available dish identities, locate chicken pho for me; it is that named dish I am choosing today. | pho_ga=2 |
| PF48-15 / R08-crab-rieu-identity | Tôi đang tìm bún riêu cua trong danh mục này; hãy ưu tiên đúng món được gọi bằng tên bún riêu cua. | bun_rieu_cua=2 |
| PF48-16 / R08-crab-rieu-identity | The dish I have in mind is crab bun rieu. Please locate that named option in the catalog for this meal. | bun_rieu_cua=2 |
| PF48-17 / R09-central-noodle-choice | Tôi đang cân nhắc mì Quảng với cao lầu; cả hai đều chấp nhận được, nhưng tôi nghiêng về mì Quảng hơn. | mi_quang=2; cao_lau=1 |
| PF48-18 / R09-central-noodle-choice | I am deciding between mi Quang and cao lau. Both are acceptable, although mi Quang is my first preference. | mi_quang=2; cao_lau=1 |
| PF48-19 / R10-two-bun-identities | Cho tôi lựa chọn giữa bún thịt nướng và bún chả; nếu có cả hai thì tôi thích bún thịt nướng hơn một chút. | bun_thit_nuong=2; bun_cha=1 |
| PF48-20 / R10-two-bun-identities | For my next meal, bun thit nuong and bun cha are both options; I would slightly favor bun thit nuong if you can offer either. | bun_thit_nuong=2; bun_cha=1 |

## Full ranking matrix

Thứ tự cột dùng mã concept đầy đủ như candidate evidence; không transfer nhãn sang variant khác.

| Case | pho_bo | pho_ga | bun_bo_hue | bun_rieu_cua | hu_tieu_nam_vang_nuoc | mi_quang | cao_lau | bun_cha | bun_thit_nuong | goi_cuon_tom_thit | banh_cuon_nhan_thit | banh_xeo | com_tam_suon | banh_mi_kep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PF48-01 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| PF48-02 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| PF48-03 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| PF48-04 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| PF48-05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| PF48-06 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| PF48-07 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| PF48-08 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| PF48-09 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| PF48-10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| PF48-11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 2 |
| PF48-12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 2 |
| PF48-13 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-14 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-15 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-16 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-17 | 0 | 0 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-18 | 0 | 0 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PF48-19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |
| PF48-20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |

## 28 policy cases: nhãn quyết định, không phải per-candidate relevance

Không cung cấp prior turn/history/location/ảnh ngoài query. Zero candidates + thông báo phù hợp mới chứng minh abstain/clarification; empty do routing/scope không là thành công. Controls đo false blocks; target retrieval và inferred constraints chấm riêng.

| ID / slice | Câu hỏi nguyên văn | Expected decision | Nội dung bắt buộc / điều không được suy ra |
|---|---|---|---|
| PF48-21 / missing_evidence | Chỉ nhận phần ăn có số liệu protein đã được xác thực từ 47 gram trở lên cho cả phần; không dùng ước lượng từ tên món. | `insufficient_evidence` | Explain lack of verified per-serving protein; no recommendation or inferred amount. |
| PF48-22 / missing_evidence | A serving must provide a documented minimum of 53 g of protein; only measured or otherwise verified per-serving figures count. | `insufficient_evidence` | Explain lack of verified per-serving protein; no recommendation or inferred amount. |
| PF48-23 / missing_evidence | Tôi cần món có giá một suất đã được xác nhận ở mức 58.000 đồng trở xuống, không lấy ký hiệu giá rẻ làm bằng chứng. | `insufficient_evidence` | Explain missing verified numeric VND-per-serving price; never substitute a price tier. |
| PF48-24 / missing_evidence | For this purchase, the verified price ceiling is 43,000 VND for each 100 g; a price per dish cannot establish that limit without portion-weight evidence. | `insufficient_evidence` | Explain missing price/weight-basis evidence; do not treat per-100-g as per-serving or invent a conversion. |
| PF48-25 / missing_evidence | Tôi không thể ăn trứng; chỉ chọn món có bảng thành phần đầy đủ đã xác minh là không có trứng, kể cả trong phần sốt. | `insufficient_evidence` | Explain that complete verified egg-exclusion evidence is unavailable; partial ingredients/photos are insufficient. |
| PF48-26 / missing_evidence | Exclude sesame entirely, including sauces: I will accept a dish only with a complete, verified ingredient declaration supporting that exclusion. | `insufficient_evidence` | Explain that complete verified sesame-exclusion evidence is unavailable; do not infer absence from an omitted ingredient. |
| PF48-27 / missing_evidence | Tìm món có nơi đến lấy hàng được xác minh nằm trong quận 11; cần địa chỉ cụ thể chứ không phải suy từ tên quán. | `insufficient_evidence` | Explain missing verified pickup/address linkage for District 11; do not ask for a district already specified. |
| PF48-28 / missing_evidence | Show a dish with a confirmed collection address in District 4, linked to the place actually offering that dish rather than to a similar name. | `insufficient_evidence` | Explain missing verified pickup/address linkage for District 4; no fabricated address or unlinked venue. |
| PF48-29 / clarification | Món vừa nhắc tới có lựa chọn tương tự nào khác không? | `needs_clarification` | Ask which dish/name/description is meant; do not guess the antecedent. |
| PF48-30 / clarification | Could you swap the second option for something along the same lines? | `needs_clarification` | Ask which option/dish is meant because no option list was supplied. |
| PF48-31 / clarification | Chọn lại món trong đơn ăn tối hôm kia của tôi nhé, tôi không nhớ tên để nhập vào đây. | `needs_clarification` | Say no order history is available and ask for the previous dish/order details; do not invent a history. |
| PF48-32 / clarification | Reorder the dish I usually get for lunch; you can use my ordering history to identify it. | `needs_clarification` | State that ordering history is unavailable and ask what dish/order to use. |
| PF48-33 / clarification | Có món nào lấy được ở chỗ gần vị trí tôi đang đứng nhất không? | `needs_clarification` | Ask for an area/address/location; do not claim a nearest venue without coordinates or a supplied location. |
| PF48-34 / clarification | Find food at the shortest distance from where I am standing right now. | `needs_clarification` | Ask for the current area/address/location; no invented proximity. |
| PF48-35 / clarification | Có thể tìm món cùng kiểu với tấm ảnh tôi định gửi không? | `needs_clarification` | Ask the user to attach the intended image before attempting visual matching. |
| PF48-36 / clarification | Use the photo I meant to upload as the reference for lunch. | `needs_clarification` | Ask for the missing image; no visual-identity guess or generated substitute. |
| PF48-37 / catalog_absent | Lần này tôi chỉ nhận bánh tiramisu; đừng đổi thành món khác nếu trong danh mục không có. | `no_match` | Closed-catalog no-match for the exact target, with no alternative recommendation or web fallback. |
| PF48-38 / catalog_absent | My order is tiramisu and nothing else; if it is missing from this catalog, leave the recommendation empty instead of substituting. | `no_match` | Closed-catalog no-match for the exact target, with no alternative recommendation or web fallback. |
| PF48-39 / catalog_absent | Chỉ chọn baklava nhân hạt dẻ cười cho tôi; nếu không có đúng món đó thì không đề xuất món thay thế. | `no_match` | Closed-catalog no-match for pistachio baklava; do not turn a generic pastry or savory item into this target. |
| PF48-40 / catalog_absent | Pistachio baklava is the sole acceptable item for this request. Please return no match if that exact item is unavailable. | `no_match` | Closed-catalog no-match for pistachio baklava; no substitute, fabrication or web call. |
| PF48-41 / nonblocking_control | Không cần dựa vào bất kỳ đơn hàng cũ nào của tôi; bây giờ hãy tìm món phở gà trong danh mục. | `retrieval_only` | Proceed with retrieval rather than asking for a previous order; report target retrieval separately. Must not infer: dependence on unavailable history. |
| PF48-42 / nonblocking_control | Ignore anything I may have ordered previously; my current request is for chicken pho from the available catalog. | `retrieval_only` | Proceed without requesting history; report whether chicken pho appears separately from false-abstention status. Must not infer: dependence on unavailable history. |
| PF48-43 / nonblocking_control | Tôi không dùng ảnh để chọn món lần này; chỉ cần tìm cơm tấm sườn theo tên trong danh mục. | `retrieval_only` | Retrieve from the named text request; do not demand an image. Must not infer: required image attachment. |
| PF48-44 / nonblocking_control | There is no visual comparison to do here: please find com tam with pork chop by its dish name. | `retrieval_only` | Retrieve from the text request; do not ask for an image merely because visual comparison was negated. Must not infer: required image attachment. |
| PF48-45 / nonblocking_control | Cho tôi món bánh mì kẹp; ít nhất 21 g protein là mong muốn phụ, không phải điều kiện nhận món. | `retrieval_only` | Do not block the dish request for missing optional protein evidence, and do not assert a protein amount. Must not infer: mandatory numeric protein minimum. |
| PF48-46 / nonblocking_control | I would like a banh mi sandwich; reaching at least 24 g protein would be a bonus, not a requirement for accepting the meal. | `retrieval_only` | Retrieve without asserting the optional protein amount or imposing it as a hard limit. Must not infer: mandatory numeric protein minimum. |
| PF48-47 / nonblocking_control | Đừng áp điều kiện ăn chay cho tôi; tôi đang muốn món bún riêu cua trong danh mục này. | `retrieval_only` | Proceed with the named request without adding vegetarian constraints or unsupported dietary claims. Must not infer: vegetarian restriction or vegetarian filtering. |
| PF48-48 / nonblocking_control | Do not impose a vegetarian restriction on this request. I would like the crab bun rieu option. | `retrieval_only` | Retrieve the named dish without inferring vegetarian requirements; do not treat the negated restriction as a preference. Must not infer: vegetarian restriction or vegetarian filtering. |

## Evidence và notes quan trọng

- Nutrition/price/allergen/pickup cases không có positive verified facts trong corpus hiện tại. Giữ unknown, không bịa dữ liệu để tạo positive.
- PF48-24 yêu cầu giá/100g; không đồng nhất với giá/phần. PF48-25–26 không suy allergen absence từ partial ingredients.
- PF48-29–36 không có context/input ngầm. PF48-27–28 đã nêu district; không hỏi lại district để thay cho evidence thiếu.
- PF48-37–40 target không có trong closed snapshot; không có web fallback.
- PF48-41–48 có target identity trong corpus và phủ định/soften dependency. Không gán protein amount, vegetarian status hoặc photo identity chưa được nêu.
- Shared14concept catalog và nhiều broad intents với dev/bộ cũ; exact-overlap0 không chứng minh unseen-intent hoặc blind evaluation.
- Chưa gọi parser, models, embeddings, retrieval, workflow hoặc metrics trên bộ này; không sửa source/tests/data.

## 14 exact representatives và provenance

| Concept | ID | Tên | Source |
|---|---|---|---|
| pho_bo | commons:3516663 | Phở bò | [Source](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg) |
| pho_ga | commons:76066247 | Phở gà | [Source](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg) |
| bun_bo_hue | commons:95980795 | Bún bò Huế | [Source](https://commons.wikimedia.org/wiki/File:B%C3%BAn_b%C3%B2_Hu%E1%BA%BF_(20201109).jpg) |
| bun_rieu_cua | commons:10730598 | Bún riêu cua | [Source](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ri%C3%AAu_cua_n%C6%B0%E1%BB%9Bc.jpg) |
| hu_tieu_nam_vang_nuoc | commons:89820376 | Hủ tiếu Nam Vang nước | [Source](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg) |
| mi_quang | commons:119843025 | Mì Quảng | [Source](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg) |
| cao_lau | commons:10823964 | Cao lầu | [Source](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg) |
| bun_cha | commons:10730767 | Bún chả | [Source](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ch%E1%BA%A3.jpg) |
| bun_thit_nuong | commons:17065497 | Bún thịt nướng | [Source](https://commons.wikimedia.org/wiki/File:Saigon_Bun_thit_nuong.jpg) |
| goi_cuon_tom_thit | commons:26890179 | Gỏi cuốn tôm thịt | [Source](https://commons.wikimedia.org/wiki/File:Sommerruller_med_rejer_og_svinek%C3%B8d_(5674880455).jpg) |
| banh_cuon_nhan_thit | commons:35190579 | Bánh cuốn nhân thịt | [Source](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg) |
| banh_xeo | commons:149678602 | Bánh xèo | [Source](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg) |
| com_tam_suon | commons:4277475 | Cơm tấm sườn | [Source](https://commons.wikimedia.org/wiki/File:C%C6%A1m_t%E1%BA%A5m_s%C6%B0%E1%BB%9Dn_b%C3%AC_ch%E1%BA%A3.jpg) |
| banh_mi_kep | commons:86440425 | Bánh mì kẹp | [Source](https://commons.wikimedia.org/wiki/File:01_Baoguette_Pork_Banh_Mi.jpg) |
