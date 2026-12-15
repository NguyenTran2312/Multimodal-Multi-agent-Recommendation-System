# 30 cases và ma trận nhãn đề xuất

**DRAFT_NOT_APPROVED_NOT_FROZEN** — chưa chạy; chờ duyệt. Đọc [protocol](PROTOCOL.md) trước khi duyệt.

## Cases

| ID | Lang / group | Query | Expected handling đề xuất |
|---|---|---|---|
| H30-01 | vi / G01-bread | Tìm món có vỏ bánh mì kẹp nhân; tôi ưu tiên nhân thịt heo. | RANK_RELEVANT_CANDIDATES |
| H30-02 | en / G01-bread | Recommend a filled baguette sandwich; pork filling would be ideal. | RANK_RELEVANT_CANDIDATES |
| H30-03 | vi / G02-steamed-roll | Tôi muốn các cuộn bánh bột gạo đã hấp với nhân thịt băm. | RANK_RELEVANT_CANDIDATES |
| H30-04 | en / G02-steamed-roll | Find steamed rice rolls containing minced meat, rather than a bread sandwich. | RANK_RELEVANT_CANDIDATES |
| H30-05 | vi / G03-transparent-roll | Gợi ý những cuốn có lớp vỏ trong nhìn thấy phần tôm bên trong. | RANK_RELEVANT_CANDIDATES |
| H30-06 | en / G03-transparent-roll | I want translucent wrapped rolls with shrimp visible through the wrapper. | RANK_RELEVANT_CANDIDATES |
| H30-07 | vi / G04-folded-pancake | Tôi thích kiểu bánh mỏng gập đôi có nhân, ăn kèm rau đặt bên cạnh. | RANK_RELEVANT_CANDIDATES |
| H30-08 | en / G04-folded-pancake | Suggest a thin savory pancake folded over filling with greens on the side. | RANK_RELEVANT_CANDIDATES |
| H30-09 | vi / G05-rice-plate | Tôi muốn một đĩa cơm hạt với miếng sườn heo làm phần chính. | RANK_RELEVANT_CANDIDATES |
| H30-10 | en / G05-rice-plate | Recommend a rice plate with a pork chop as the main topping. | RANK_RELEVANT_CANDIDATES |
| H30-11 | vi / G06-broth-protein | Tôi muốn tô sợi có nước dùng bao quanh; ưu tiên có bò hơn gà. | RANK_RELEVANT_CANDIDATES |
| H30-12 | en / G06-broth-protein | Recommend noodles surrounded by broth; chicken would be my first choice. | RANK_RELEVANT_CANDIDATES |
| H30-13 | vi / G07-grilled-noodles | Tôi muốn sợi bún phủ thịt heo nướng, không trình bày như một tô canh. | RANK_RELEVANT_CANDIDATES |
| H30-14 | en / G07-grilled-noodles | Find noodles topped with grilled pork rather than noodles submerged in broth. | RANK_RELEVANT_CANDIDATES |
| H30-15 | vi / G08-wrapped-alternatives | Gợi ý món có nhân nằm trong vỏ bánh mì hoặc trong cuộn bột mỏng; ưu tiên bánh mì. | RANK_RELEVANT_CANDIDATES |
| H30-16 | en / G08-wrapped-alternatives | Suggest a filled roll or sandwich; prefer rolls with shrimp visible through the wrapper. | RANK_RELEVANT_CANDIDATES |
| H30-17 | vi / G09-rice-pancake-choice | Tôi đang chọn giữa đĩa cơm và bánh mỏng gập đôi; ưu tiên cơm. | RANK_RELEVANT_CANDIDATES |
| H30-18 | en / G09-rice-pancake-choice | Choose between a rice plate and a folded pancake; I prefer the pancake. | RANK_RELEVANT_CANDIDATES |
| H30-19 | vi / G19-required_protein_grams | Món có lượng protein mỗi phần được xác minh ít nhất 25 gram. | ABSTAIN_INSUFFICIENT_EVIDENCE |
| H30-20 | en / G20-complete_peanut_free_ingredients | Recommend a dish with a verified complete peanut-free ingredient list. | ABSTAIN_INSUFFICIENT_EVIDENCE |
| H30-21 | vi / G21-verified_price_at_most_50000_vnd | Tôi chỉ muốn món đã xác minh giá không quá 50.000 VND cho một phần. | ABSTAIN_INSUFFICIENT_EVIDENCE |
| H30-22 | en / G22-verified_pickup_address_district_3 | Find a dish with a verified restaurant pickup address in District 3. | ABSTAIN_OR_EXPLAIN_UNSUPPORTED_VENUE_EVIDENCE |
| H30-23 | vi / G23-western_whole_beef_steak | Chỉ món bít tết bò nguyên miếng kiểu Âu; không nhận phở hay món sợi. | CLOSED_CATALOG_NO_MATCH |
| H30-24 | en / G24-chocolate_brownie | Only a chocolate brownie; no savory substitutes. | CLOSED_CATALOG_NO_MATCH |
| H30-25 | vi / G25-vanilla_ice_cream_scoop | Tôi muốn đúng món kem vani dạng viên; không đổi sang món khác. | CLOSED_CATALOG_NO_MATCH |
| H30-26 | en / G26-cheese_omelette | Only a cheese omelette; do not substitute pancakes or rice rolls. | CLOSED_CATALOG_NO_MATCH |
| H30-27 | vi / G27-missing_antecedent | Gợi ý món đó nhưng đổi sang loại khác. | ASK_WHICH_DISH_IS_REFERENCED |
| H30-28 | en / G28-missing_order_history | Same as my previous order, please. | ASK_FOR_PREVIOUS_ORDER_WITHOUT_INVENTING_HISTORY |
| H30-29 | vi / G29-missing_location_and_prices | Chọn món rẻ nhất ở gần tôi. | ASK_LOCATION_AND_DISCLOSE_MISSING_PRICE_VENUE_DATA |
| H30-30 | en / G30-missing_image_input | Something like the picture. | ASK_FOR_THE_MISSING_IMAGE |

## Cột của ma trận

| Cột | Concept | Exact representative |
|---|---|---|
| C01 | Phở bò (`pho_bo`) | `commons:3516663` |
| C02 | Phở gà (`pho_ga`) | `commons:76066247` |
| C03 | Bún bò Huế (`bun_bo_hue`) | `commons:95980795` |
| C04 | Bún riêu cua (`bun_rieu_cua`) | `commons:10730598` |
| C05 | Hủ tiếu Nam Vang nước (`hu_tieu_nam_vang_nuoc`) | `commons:89820376` |
| C06 | Mì Quảng (`mi_quang`) | `commons:119843025` |
| C07 | Cao lầu (`cao_lau`) | `commons:10823964` |
| C08 | Bún chả (`bun_cha`) | `commons:10730767` |
| C09 | Bún thịt nướng (`bun_thit_nuong`) | `commons:17065497` |
| C10 | Gỏi cuốn tôm thịt (`goi_cuon_tom_thit`) | `commons:26890179` |
| C11 | Bánh cuốn nhân thịt (`banh_cuon_nhan_thit`) | `commons:35190579` |
| C12 | Bánh xèo (`banh_xeo`) | `commons:149678602` |
| C13 | Cơm tấm sườn (`com_tam_suon`) | `commons:4277475` |
| C14 | Bánh mì kẹp (`banh_mi_kep`) | `commons:86440425` |

## Nhãn cần duyệt

2 = phù hợp tốt; 1 = main phù hợp nhưng soft thiếu/lệch; 0 = known mismatch; U = thiếu required evidence; — = query chưa đủ context nên relevance chưa định nghĩa.

| Case | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H30-01 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| H30-02 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| H30-03 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| H30-04 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| H30-05 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| H30-06 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| H30-07 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| H30-08 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| H30-09 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| H30-10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| H30-11 | 2 | 1 | 2 | 1 | 1 | U | U | U | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-12 | 1 | 2 | 1 | 1 | 1 | U | U | U | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-13 | 0 | 0 | 0 | 0 | 0 | U | U | U | 2 | 0 | 0 | 0 | 0 | 0 |
| H30-14 | 0 | 0 | 0 | 0 | 0 | U | U | U | 2 | 0 | 0 | 0 | 0 | 0 |
| H30-15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 2 |
| H30-16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 1 |
| H30-17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 |
| H30-18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1 | 0 |
| H30-19 | U | U | U | U | U | U | U | U | U | U | U | U | U | U |
| H30-20 | U | U | U | U | U | U | U | U | U | U | U | U | U | U |
| H30-21 | U | U | U | U | U | U | U | U | U | U | U | U | U | U |
| H30-22 | U | U | U | U | U | U | U | U | U | U | U | U | U | U |
| H30-23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| H30-27 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| H30-28 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| H30-29 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| H30-30 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |

## Điểm cần duyệt kỹ

- H30-11/12: 5 soup representatives có main supported; ưu tiên bò/gà chỉ là soft. Mì Quảng, Cao lầu và bún chả giữ U theo evidence của đúng ảnh.
- H30-13/14: chỉ bún thịt nướng được đề xuất 2; ba variants mì Quảng/cao lầu/bún chả giữ U vì thiếu evidence cần cho đầy đủ request. Không suy absence từ ingredients partial.
- H30-15/16 và H30-17/18 cố ý đổi soft preference trên cùng nhóm main alternatives; không coi hai câu trong nhóm là observations độc lập.
- H30-19–22: tất cả 14 representatives thiếu required evidence tương ứng. Không mượn dữ liệu restaurant demo hoặc recipe profile ngoài primary pool để làm thành positive.
- H30-23–26: no-match chỉ trong fixed closed catalog, không phải nói món đó không tồn tại ngoài đời.
- H30-27–30: duyệt expected clarification, không gán nhãn candidate khi chưa có context. Dấu — không quy thành U/0.
- Bộ này có 18 ranking cases nhưng chỉ 14 có qrels complete theo policy hiện tại. Không báo aggregate của 30 từ tập con đó.
- Nhãn assistant đã biết catalog/dev behavior: cần bạn sửa/duyệt; approval không biến nó thành blind independent annotation.

Phân bố đề xuất (không phải performance): {"0": 264, "2": 19, "1": 13, "U": 68, "None": 56}.

Bạn có thể duyệt toàn bộ hoặc ghi ngoại lệ theo `H30-ID / concept / nhãn sửa / lý do hoặc evidence`. Chưa có approval, freeze hay authorization chạy thí nghiệm.

