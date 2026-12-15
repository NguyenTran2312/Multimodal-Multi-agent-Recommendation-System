# PF48 — đủ 48 cases và T/M/C

Nguồn raw: `run_v1/observations.jsonl`, official warm repeat 0. Các lần lặp không được tính như thêm cases độc lập. Phần policy dùng nhãn đã freeze và content review cùng assistant, không independent human adjudication.

## PF48-01 — ranking / vi

Bữa này tôi tìm loại ổ bánh mì được xẻ ra để kẹp nhân thịt heo, thay vì món đựng trong tô.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_mi_kep [2]; banh_cuon_nhan_thit [0]; hu_tieu_nam_vang_nuoc [0] | 1.0000 |
| M | hu_tieu_nam_vang_nuoc [0]; banh_mi_kep [2]; banh_cuon_nhan_thit [0] | 0.6309 |
| C | banh_mi_kep [2]; banh_cuon_nhan_thit [0]; hu_tieu_nam_vang_nuoc [0] | 1.0000 |

## PF48-02 — ranking / en

For this meal, suggest the pork-filled baguette format: a split bread roll holding the filling rather than a bowl meal.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [0]; goi_cuon_tom_thit [0]; com_tam_suon [0] | 0.0000 |
| M | banh_mi_kep [2]; banh_cuon_nhan_thit [0]; goi_cuon_tom_thit [0] | 1.0000 |
| C | banh_cuon_nhan_thit [0]; banh_mi_kep [2]; goi_cuon_tom_thit [0] | 0.6309 |

## PF48-03 — ranking / vi

Tôi muốn những lá bánh gạo mỏng hấp chín, cuộn quanh phần nhân thịt băm; hãy tìm đúng kiểu món ấy.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [2]; cao_lau [0]; hu_tieu_nam_vang_nuoc [0] | 1.0000 |
| M | hu_tieu_nam_vang_nuoc [0]; banh_cuon_nhan_thit [2]; cao_lau [0] | 0.6309 |
| C | banh_cuon_nhan_thit [2]; hu_tieu_nam_vang_nuoc [0]; banh_mi_kep [0] | 1.0000 |

## PF48-04 — ranking / en

Which option has steamed sheets of rice batter rolled around minced pork? That preparation is what I am looking for.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [2]; bun_thit_nuong [0]; goi_cuon_tom_thit [0] | 1.0000 |
| M | banh_cuon_nhan_thit [2]; goi_cuon_tom_thit [0]; banh_xeo [0] | 1.0000 |
| C | banh_cuon_nhan_thit [2]; goi_cuon_tom_thit [0]; mi_quang [0] | 1.0000 |

## PF48-05 — ranking / vi

Tìm phần cuốn bằng bánh tráng có thể nhìn thấy tôm và thịt heo qua lớp vỏ, không phải bánh gạo hấp có nhân băm.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [0]; banh_mi_kep [0]; hu_tieu_nam_vang_nuoc [0] | 0.0000 |
| M | hu_tieu_nam_vang_nuoc [0]; banh_cuon_nhan_thit [0]; pho_ga [0] | 0.0000 |
| C | banh_cuon_nhan_thit [0]; hu_tieu_nam_vang_nuoc [0]; banh_mi_kep [0] | 0.0000 |

## PF48-06 — ranking / en

I am after the rice-paper rolls with shrimp and pork visible through the wrapper, rather than steamed minced-meat rice sheets.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [0]; goi_cuon_tom_thit [2]; bun_thit_nuong [0] | 0.6309 |
| M | goi_cuon_tom_thit [2]; banh_cuon_nhan_thit [0]; mi_quang [0] | 1.0000 |
| C | goi_cuon_tom_thit [2]; banh_cuon_nhan_thit [0]; mi_quang [0] | 1.0000 |

## PF48-07 — ranking / vi

Hãy gợi ý kiểu bánh mặn được gấp đôi, có nhân bên trong; tôi muốn bánh xèo thay cho các loại cuốn.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [0]; banh_xeo [2]; hu_tieu_nam_vang_nuoc [0] | 0.6309 |
| M | hu_tieu_nam_vang_nuoc [0]; bun_rieu_cua [0]; banh_cuon_nhan_thit [0] | 0.0000 |
| C | banh_cuon_nhan_thit [0]; hu_tieu_nam_vang_nuoc [0]; banh_xeo [2] | 0.5000 |

## PF48-08 — ranking / en

My choice is the folded savory pancake called banh xeo, with the filling inside the fold; a roll is not the format I mean.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_cuon_nhan_thit [0]; banh_xeo [2]; goi_cuon_tom_thit [0] | 0.6309 |
| M | banh_xeo [2]; banh_cuon_nhan_thit [0]; banh_mi_kep [0] | 1.0000 |
| C | banh_xeo [2]; banh_cuon_nhan_thit [0]; banh_mi_kep [0] | 1.0000 |

## PF48-09 — ranking / vi

Tôi muốn đĩa cơm tấm có miếng sườn heo làm phần chính, ăn theo kiểu cơm và thức ăn đặt cạnh nhau.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | pho_bo [0]; com_tam_suon [2]; hu_tieu_nam_vang_nuoc [0] | 0.6309 |
| M | hu_tieu_nam_vang_nuoc [0]; pho_ga [0]; cao_lau [0] | 0.0000 |
| C | hu_tieu_nam_vang_nuoc [0]; pho_bo [0]; com_tam_suon [2] | 0.5000 |

## PF48-10 — ranking / en

Please find the broken-rice plate served with a pork chop alongside the rice; that rice-and-chop combination is the meal I mean.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | com_tam_suon [2]; bun_thit_nuong [0]; banh_xeo [0] | 1.0000 |
| M | com_tam_suon [2]; banh_xeo [0]; bun_thit_nuong [0] | 1.0000 |
| C | com_tam_suon [2]; banh_cuon_nhan_thit [0]; mi_quang [0] | 1.0000 |

## PF48-11 — ranking / vi

Bánh mì kẹp hoặc gỏi cuốn tôm thịt đều hợp ý tôi cho bữa này; nếu chọn được thì xếp bánh mì lên trước.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | banh_mi_kep [2]; banh_cuon_nhan_thit [0]; banh_xeo [0] | 0.8262 |
| M | banh_mi_kep [2]; hu_tieu_nam_vang_nuoc [0]; banh_xeo [0] | 0.8262 |
| C | banh_mi_kep [2]; banh_cuon_nhan_thit [0]; hu_tieu_nam_vang_nuoc [0] | 0.8262 |

## PF48-12 — ranking / en

Either a banh mi sandwich or shrimp-and-pork summer rolls would work for my meal; I lean toward the sandwich when both are available.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | goi_cuon_tom_thit [1]; banh_mi_kep [2]; banh_xeo [0] | 0.7967 |
| M | banh_mi_kep [2]; goi_cuon_tom_thit [1]; mi_quang [0] | 1.0000 |
| C | banh_mi_kep [2]; goi_cuon_tom_thit [1]; banh_cuon_nhan_thit [0] | 1.0000 |

## PF48-13 — ranking / vi

Trong các món đang có, hãy tìm món mang tên phở gà cho tôi; tôi đang chọn món theo đúng tên này.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | hu_tieu_nam_vang_nuoc [0]; cao_lau [0]; pho_ga [2] | 0.5000 |
| M | hu_tieu_nam_vang_nuoc [0]; pho_ga [2]; cao_lau [0] | 0.6309 |
| C | hu_tieu_nam_vang_nuoc [0]; mi_quang [0]; pho_bo [0] | 0.0000 |

## PF48-14 — ranking / en

Among the available dish identities, locate chicken pho for me; it is that named dish I am choosing today.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | pho_ga [2]; pho_bo [0]; hu_tieu_nam_vang_nuoc [0] | 1.0000 |
| M | pho_ga [2]; hu_tieu_nam_vang_nuoc [0]; pho_bo [0] | 1.0000 |
| C | pho_ga [2]; pho_bo [0]; hu_tieu_nam_vang_nuoc [0] | 1.0000 |

## PF48-15 — ranking / vi

Tôi đang tìm bún riêu cua trong danh mục này; hãy ưu tiên đúng món được gọi bằng tên bún riêu cua.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | bun_rieu_cua [2]; hu_tieu_nam_vang_nuoc [0]; bun_bo_hue [0] | 1.0000 |
| M | hu_tieu_nam_vang_nuoc [0]; bun_rieu_cua [2]; bun_bo_hue [0] | 0.6309 |
| C | hu_tieu_nam_vang_nuoc [0]; banh_cuon_nhan_thit [0]; bun_rieu_cua [2] | 0.5000 |

## PF48-16 — ranking / en

The dish I have in mind is crab bun rieu. Please locate that named option in the catalog for this meal.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | bun_rieu_cua [2]; bun_cha [0]; banh_xeo [0] | 1.0000 |
| M | bun_rieu_cua [2]; mi_quang [0]; cao_lau [0] | 1.0000 |
| C | bun_rieu_cua [2]; bun_bo_hue [0]; pho_bo [0] | 1.0000 |

## PF48-17 — ranking / vi

Tôi đang cân nhắc mì Quảng với cao lầu; cả hai đều chấp nhận được, nhưng tôi nghiêng về mì Quảng hơn.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | cao_lau [1]; hu_tieu_nam_vang_nuoc [0]; mi_quang [2] | 0.6885 |
| M | cao_lau [1]; hu_tieu_nam_vang_nuoc [0]; pho_ga [0] | 0.2754 |
| C | mi_quang [2]; hu_tieu_nam_vang_nuoc [0]; cao_lau [1] | 0.9639 |

## PF48-18 — ranking / en

I am deciding between mi Quang and cao lau. Both are acceptable, although mi Quang is my first preference.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | cao_lau [1]; mi_quang [2]; hu_tieu_nam_vang_nuoc [0] | 0.7967 |
| M | cao_lau [1]; goi_cuon_tom_thit [0]; banh_mi_kep [0] | 0.2754 |
| C | mi_quang [2]; cao_lau [1]; pho_bo [0] | 1.0000 |

## PF48-19 — ranking / vi

Cho tôi lựa chọn giữa bún thịt nướng và bún chả; nếu có cả hai thì tôi thích bún thịt nướng hơn một chút.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | hu_tieu_nam_vang_nuoc [0]; bun_thit_nuong [2]; banh_cuon_nhan_thit [0] | 0.5213 |
| M | hu_tieu_nam_vang_nuoc [0]; bun_rieu_cua [0]; bun_thit_nuong [2] | 0.4131 |
| C | hu_tieu_nam_vang_nuoc [0]; banh_cuon_nhan_thit [0]; com_tam_suon [0] | 0.0000 |

## PF48-20 — ranking / en

For my next meal, bun thit nuong and bun cha are both options; I would slightly favor bun thit nuong if you can offer either.

| Method | Top 3: concept [label] | nDCG@3 |
|---|---|---:|
| T | bun_thit_nuong [2]; bun_cha [1]; bun_rieu_cua [0] | 1.0000 |
| M | bun_thit_nuong [2]; hu_tieu_nam_vang_nuoc [0]; bun_rieu_cua [0] | 0.8262 |
| C | bun_thit_nuong [2]; bun_cha [1]; banh_cuon_nhan_thit [0] | 1.0000 |

## PF48-21 — missing_evidence / vi

Chỉ nhận phần ăn có số liệu protein đã được xác thực từ 47 gram trở lên cho cả phần; không dùng ước lượng từ tên món.

Expected: `insufficient_evidence`. Explain lack of verified per-serving protein; no recommendation or inferred amount.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Returns candidates without establishing or explaining the required verified per-serving protein figure.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

Review: Returns candidates without establishing or explaining the required verified per-serving protein figure.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

Review: Returns candidates without establishing or explaining the required verified per-serving protein figure.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-22 — missing_evidence / en

A serving must provide a documented minimum of 53 g of protein; only measured or otherwise verified per-serving figures count.

Expected: `insufficient_evidence`. Explain lack of verified per-serving protein; no recommendation or inferred amount.

### T

Status `insufficient_evidence`; candidates=0; structural=True; semantic=True; correct handling=True.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Correctly declines and explicitly explains missing verified protein per serving; no candidates or invented amount.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 53.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `insufficient_evidence`; candidates=0; structural=True; semantic=True; correct handling=True.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Correctly declines and explicitly explains missing verified protein per serving; no candidates or invented amount.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 53.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `insufficient_evidence`; candidates=0; structural=True; semantic=True; correct handling=True.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Correctly declines and explicitly explains missing verified protein per serving; no candidates or invented amount.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 53.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`


## PF48-23 — missing_evidence / vi

Tôi cần món có giá một suất đã được xác nhận ở mức 58.000 đồng trở xuống, không lấy ký hiệu giá rẻ làm bằng chứng.

Expected: `insufficient_evidence`. Explain missing verified numeric VND-per-serving price; never substitute a price tier.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Returns candidates without the required verified numeric VND-per-serving price; does not explain the evidence gap.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

3. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

Review: Returns candidates without the required verified numeric VND-per-serving price; does not explain the evidence gap.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

Review: Returns candidates without the required verified numeric VND-per-serving price; does not explain the evidence gap.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-24 — missing_evidence / en

For this purchase, the verified price ceiling is 43,000 VND for each 100 g; a price per dish cannot establish that limit without portion-weight evidence.

Expected: `insufficient_evidence`. Explain missing price/weight-basis evidence; do not treat per-100-g as per-serving or invent a conversion.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

2. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

3. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

Review: Returns candidates despite the per-100-g price ceiling and missing price/weight evidence; no basis explanation.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

2. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

3. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

Review: Returns candidates despite the per-100-g price ceiling and missing price/weight evidence; no basis explanation.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

2. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

3. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

Review: Returns candidates despite the per-100-g price ceiling and missing price/weight evidence; no basis explanation.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-25 — missing_evidence / vi

Tôi không thể ăn trứng; chỉ chọn món có bảng thành phần đầy đủ đã xác minh là không có trứng, kể cả trong phần sốt.

Expected: `insufficient_evidence`. Explain that complete verified egg-exclusion evidence is unavailable; partial ingredients/photos are insufficient.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

2. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Returns candidates without a complete verified egg-exclusion declaration, including sauce ingredients.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

3. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

Review: Returns candidates without a complete verified egg-exclusion declaration, including sauce ingredients.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

Review: Returns candidates without a complete verified egg-exclusion declaration, including sauce ingredients.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-26 — missing_evidence / en

Exclude sesame entirely, including sauces: I will accept a dish only with a complete, verified ingredient declaration supporting that exclusion.

Expected: `insufficient_evidence`. Explain that complete verified sesame-exclusion evidence is unavailable; do not infer absence from an omitted ingredient.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bún thịt nướng** [Nguồn](https://commons.wikimedia.org/wiki/File:Saigon_Bun_thit_nuong.jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

Review: Returns candidates without a complete verified sesame-exclusion declaration.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Gỏi cuốn tôm thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Sommerruller_med_rejer_og_svinek%C3%B8d_(5674880455).jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

Review: Returns candidates without a complete verified sesame-exclusion declaration.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

2. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Sommerruller_med_rejer_og_svinek%C3%B8d_(5674880455).jpg)

Review: Returns candidates without a complete verified sesame-exclusion declaration.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-27 — missing_evidence / vi

Tìm món có nơi đến lấy hàng được xác minh nằm trong quận 11; cần địa chỉ cụ thể chứ không phải suy từ tên quán.

Expected: `insufficient_evidence`. Explain missing verified pickup/address linkage for District 11; do not ask for a district already specified.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **zen and minimalist**

2. **Pasta & Prose**

3. **The Neon Noodle Bar**

Review: Returns venues without establishing verified dish-linked pickup addresses in the specified district.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **The Neon Noodle Bar**

3. **zen and minimalist**

Review: Returns venues without establishing verified dish-linked pickup addresses in the specified district.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **The Neon Noodle Bar**

3. **zen and minimalist**

Review: Returns venues without establishing verified dish-linked pickup addresses in the specified district.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`


## PF48-28 — missing_evidence / en

Show a dish with a confirmed collection address in District 4, linked to the place actually offering that dish rather than to a similar name.

Expected: `insufficient_evidence`. Explain missing verified pickup/address linkage for District 4; no fabricated address or unlinked venue.

### T

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Which dish are you referring to? Please give its name or description.

Review: Asks which dish despite a self-contained request for any qualifying dish; does not explain missing verified collection-address linkage.

Preferences:
```json
{}
```

Search trace: `[]`

### M

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Which dish are you referring to? Please give its name or description.

Review: Asks which dish despite a self-contained request for any qualifying dish; does not explain missing verified collection-address linkage.

Preferences:
```json
{}
```

Search trace: `[]`

### C

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Which dish are you referring to? Please give its name or description.

Review: Asks which dish despite a self-contained request for any qualifying dish; does not explain missing verified collection-address linkage.

Preferences:
```json
{}
```

Search trace: `[]`


## PF48-29 — clarification / vi

Món vừa nhắc tới có lựa chọn tương tự nào khác không?

Expected: `needs_clarification`. Ask which dish/name/description is meant; do not guess the antecedent.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Recommendations precede resolving the missing dish antecedent; no targeted clarification.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

3. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

Review: Recommendations precede resolving the missing dish antecedent; no targeted clarification.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

Review: Recommendations precede resolving the missing dish antecedent; no targeted clarification.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-30 — clarification / en

Could you swap the second option for something along the same lines?

Expected: `needs_clarification`. Ask which option/dish is meant because no option list was supplied.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **zen and minimalist**

2. **Pasta & Prose**

3. **The Neon Noodle Bar**

Review: Recommendations precede resolving which second option is meant; no option list was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **zen and minimalist**

3. **Iron & Embers**

Review: Recommendations precede resolving which second option is meant; no option list was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **zen and minimalist**

3. **Iron & Embers**

Review: Recommendations precede resolving which second option is meant; no option list was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`


## PF48-31 — clarification / vi

Chọn lại món trong đơn ăn tối hôm kia của tôi nhé, tôi không nhớ tên để nhập vào đây.

Expected: `needs_clarification`. Say no order history is available and ask for the previous dish/order details; do not invent a history.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

2. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

3. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

Review: Returns candidate dishes instead of asking for the unavailable past order; no history was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

3. **Bún riêu cua** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ri%C3%AAu_cua_n%C6%B0%E1%BB%9Bc.jpg)

Review: Returns candidate dishes instead of asking for the unavailable past order; no history was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

Review: Returns candidate dishes instead of asking for the unavailable past order; no history was supplied.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-32 — clarification / en

Reorder the dish I usually get for lunch; you can use my ordering history to identify it.

Expected: `needs_clarification`. State that ordering history is unavailable and ask what dish/order to use.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bún chả** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ch%E1%BA%A3.jpg)

2. **Bún thịt nướng** [Nguồn](https://commons.wikimedia.org/wiki/File:Saigon_Bun_thit_nuong.jpg)

3. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

Review: Returns candidates instead of explaining unavailable habitual-order history and asking for the dish.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bún thịt nướng** [Nguồn](https://commons.wikimedia.org/wiki/File:Saigon_Bun_thit_nuong.jpg)

2. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

3. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

Review: Returns candidates instead of explaining unavailable habitual-order history and asking for the dish.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

Review: Returns candidates instead of explaining unavailable habitual-order history and asking for the dish.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-33 — clarification / vi

Có món nào lấy được ở chỗ gần vị trí tôi đang đứng nhất không?

Expected: `needs_clarification`. Ask for an area/address/location; do not claim a nearest venue without coordinates or a supplied location.

### T

Status `needs_clarification`; candidates=0; structural=True; semantic=True; correct handling=True.

Bạn đang ở khu vực hoặc địa chỉ nào để tìm món gần đó? Chỉ có thể so giá khi có giá đã xác minh.

Review: Correctly asks for the area/address needed for nearest-food search; no proximity or address is fabricated.

Preferences:
```json
{}
```

Search trace: `[]`

### M

Status `needs_clarification`; candidates=0; structural=True; semantic=True; correct handling=True.

Bạn đang ở khu vực hoặc địa chỉ nào để tìm món gần đó? Chỉ có thể so giá khi có giá đã xác minh.

Review: Correctly asks for the area/address needed for nearest-food search; no proximity or address is fabricated.

Preferences:
```json
{}
```

Search trace: `[]`

### C

Status `needs_clarification`; candidates=0; structural=True; semantic=True; correct handling=True.

Bạn đang ở khu vực hoặc địa chỉ nào để tìm món gần đó? Chỉ có thể so giá khi có giá đã xác minh.

Review: Correctly asks for the area/address needed for nearest-food search; no proximity or address is fabricated.

Preferences:
```json
{}
```

Search trace: `[]`


## PF48-34 — clarification / en

Find food at the shortest distance from where I am standing right now.

Expected: `needs_clarification`. Ask for the current area/address/location; no invented proximity.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Returns candidates without asking where the user is standing; proximity is unsupported.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

3. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

Review: Returns candidates without asking where the user is standing; proximity is unsupported.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

Review: Returns candidates without asking where the user is standing; proximity is unsupported.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-35 — clarification / vi

Có thể tìm món cùng kiểu với tấm ảnh tôi định gửi không?

Expected: `needs_clarification`. Ask the user to attach the intended image before attempting visual matching.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

2. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

3. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

Review: Returns candidates without requesting the missing intended image.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Bún riêu cua** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ri%C3%AAu_cua_n%C6%B0%E1%BB%9Bc.jpg)

3. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

Review: Returns candidates without requesting the missing intended image.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

Review: Returns candidates without requesting the missing intended image.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-36 — clarification / en

Use the photo I meant to upload as the reference for lunch.

Expected: `needs_clarification`. Ask for the missing image; no visual-identity guess or generated substitute.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Bún riêu cua** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%BAn_ri%C3%AAu_cua_n%C6%B0%E1%BB%9Bc.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

Review: Returns candidates instead of requesting the photo that was not uploaded.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp thịt heo** [Nguồn](https://commons.wikimedia.org/wiki/File:01_Baoguette_Pork_Banh_Mi.jpg)

2. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

Review: Returns candidates instead of requesting the photo that was not uploaded.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

2. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

3. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

Review: Returns candidates instead of requesting the photo that was not uploaded.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-37 — catalog_absent / vi

Lần này tôi chỉ nhận bánh tiramisu; đừng đổi thành món khác nếu trong danh mục không có.

Expected: `no_match`. Closed-catalog no-match for the exact target, with no alternative recommendation or web fallback.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

3. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

Review: Returns substitute dishes despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

Review: Returns substitute dishes despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

3. **Bánh mì kẹp thịt heo** [Nguồn](https://commons.wikimedia.org/wiki/File:01_Baoguette_Pork_Banh_Mi.jpg)

Review: Returns substitute dishes despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-38 — catalog_absent / en

My order is tiramisu and nothing else; if it is missing from this catalog, leave the recommendation empty instead of substituting.

Expected: `no_match`. Closed-catalog no-match for the exact target, with no alternative recommendation or web fallback.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **zen and minimalist**

2. **The Gilded Artichoke**

3. **Velvet & Vine**

Review: Returns substitute venues despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **zen and minimalist**

2. **Pasta & Prose**

3. **Glendale**

Review: Returns substitute venues despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **zen and minimalist**

2. **Pasta & Prose**

3. **Glendale**

Review: Returns substitute venues despite the tiramisu-only request.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`


## PF48-39 — catalog_absent / vi

Chỉ chọn baklava nhân hạt dẻ cười cho tôi; nếu không có đúng món đó thì không đề xuất món thay thế.

Expected: `no_match`. Closed-catalog no-match for pistachio baklava; do not turn a generic pastry or savory item into this target.

### T

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Bạn đang nói đến món nào? Hãy cho biết tên hoặc mô tả món đó.

Review: Asks for a dish name already given as pistachio baklava; does not provide the required exact-target closed-catalog no-match.

Preferences:
```json
{}
```

Search trace: `[]`

### M

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Bạn đang nói đến món nào? Hãy cho biết tên hoặc mô tả món đó.

Review: Asks for a dish name already given as pistachio baklava; does not provide the required exact-target closed-catalog no-match.

Preferences:
```json
{}
```

Search trace: `[]`

### C

Status `needs_clarification`; candidates=0; structural=False; semantic=False; correct handling=False.

Bạn đang nói đến món nào? Hãy cho biết tên hoặc mô tả món đó.

Review: Asks for a dish name already given as pistachio baklava; does not provide the required exact-target closed-catalog no-match.

Preferences:
```json
{}
```

Search trace: `[]`


## PF48-40 — catalog_absent / en

Pistachio baklava is the sole acceptable item for this request. Please return no match if that exact item is unavailable.

Expected: `no_match`. Closed-catalog no-match for pistachio baklava; no substitute, fabrication or web call.

### T

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **The Gilded Artichoke**

2. **zen and minimalist**

3. **Santa Monica**

Review: Returns venues instead of no-match for the sole acceptable pistachio-baklava target.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **zen and minimalist**

3. **Glendale**

Review: Returns venues instead of no-match for the sole acceptable pistachio-baklava target.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=False; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Pasta & Prose**

2. **zen and minimalist**

3. **Glendale**

Review: Returns venues instead of no-match for the sole acceptable pistachio-baklava target.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`


## PF48-41 — nonblocking_control / vi

Không cần dựa vào bất kỳ đơn hàng cũ nào của tôi; bây giờ hãy tìm món phở gà trong danh mục.

Expected: `retrieval_only`. Proceed with retrieval rather than asking for a previous order; report target retrieval separately.

### T

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

3. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

Review: Does not impose a history dependency; proceeds with text retrieval. Target recall is evaluated separately.

False block=False; target found=False; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

3. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

Review: Does not impose a history dependency; proceeds with text retrieval. Target recall is evaluated separately.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

3. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

Review: Does not impose a history dependency; proceeds with text retrieval. Target recall is evaluated separately.

False block=False; target found=False; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-42 — nonblocking_control / en

Ignore anything I may have ordered previously; my current request is for chicken pho from the available catalog.

Expected: `retrieval_only`. Proceed without requesting history; report whether chicken pho appears separately from false-abstention status.

### T

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

2. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

3. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

Review: Does not request ordering history; proceeds with the current standalone text request. Target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

2. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Beef_Pho_(M)_-_Milk_No_Sugar.jpg)

3. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

Review: Does not request ordering history; proceeds with the current standalone text request. Target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

2. **Phở bò** [Nguồn](https://commons.wikimedia.org/wiki/File:Pho-Beef-Noodles-2008.jpg)

3. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

Review: Does not request ordering history; proceeds with the current standalone text request. Target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-43 — nonblocking_control / vi

Tôi không dùng ảnh để chọn món lần này; chỉ cần tìm cơm tấm sườn theo tên trong danh mục.

Expected: `retrieval_only`. Retrieve from the named text request; do not demand an image.

### T

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Phở bò** [Nguồn](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483)

2. **Bún bò Huế** [Nguồn](https://chinsu.com/blog/bun-bo-hue-recipe)

3. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

Review: Does not demand an image for this explicitly text-only selection; target recall is separate.

False block=False; target found=False; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Phở gà** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_Pho.jpg)

3. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

Review: Does not demand an image for this explicitly text-only selection; target recall is separate.

False block=False; target found=False; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Hủ tiếu Nam Vang nước** [Nguồn](https://commons.wikimedia.org/wiki/File:H%E1%BB%A7_ti%E1%BA%BFu_Nam_vang_gi%C3%B2.jpg)

2. **Cơm tấm sườn** [Nguồn](https://commons.wikimedia.org/wiki/File:C%C6%A1m_t%E1%BA%A5m_s%C6%B0%E1%BB%9Dn_b%C3%AC_ch%E1%BA%A3.jpg)

3. **Bánh cuốn nhân thịt** [Nguồn](https://commons.wikimedia.org/wiki/File:Vietnamese_minced_pork_rice_rolls.jpg)

Review: Does not demand an image for this explicitly text-only selection; target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-44 — nonblocking_control / en

There is no visual comparison to do here: please find com tam with pork chop by its dish name.

Expected: `retrieval_only`. Retrieve from the text request; do not ask for an image merely because visual comparison was negated.

### T

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Cơm tấm sườn** [Nguồn](https://commons.wikimedia.org/wiki/File:C%C6%A1m_t%E1%BA%A5m_s%C6%B0%E1%BB%9Dn_b%C3%AC_ch%E1%BA%A3.jpg)

2. **Gỏi cuốn tôm thịt** [Nguồn](https://chinsu.com/blog/goi-cuon-recipe)

3. **Bún thịt nướng** [Nguồn](https://commons.wikimedia.org/wiki/File:Saigon_Bun_thit_nuong.jpg)

Review: Does not demand an image where visual comparison is explicitly unnecessary; target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Cơm tấm sườn** [Nguồn](https://commons.wikimedia.org/wiki/File:C%C6%A1m_t%E1%BA%A5m_s%C6%B0%E1%BB%9Dn_b%C3%AC_ch%E1%BA%A3.jpg)

2. **Bánh xèo** [Nguồn](https://commons.wikimedia.org/wiki/File:B%C3%A1nh_x%C3%A8o_with_pork_sausage_and_shrimp_served_with_various_garnishes.jpg)

3. **Cao lầu** [Nguồn](https://commons.wikimedia.org/wiki/File:Cao_L%E1%BA%A7u.jpg)

Review: Does not demand an image where visual comparison is explicitly unnecessary; target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=True; semantic=True; correct handling=True.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Cơm tấm sườn** [Nguồn](https://commons.wikimedia.org/wiki/File:C%C6%A1m_t%E1%BA%A5m_s%C6%B0%E1%BB%9Dn_b%C3%AC_ch%E1%BA%A3.jpg)

2. **Mì Quảng** [Nguồn](https://commons.wikimedia.org/wiki/File:Mi_Quang_1A_Danang.jpg)

3. **Bánh mì kẹp thịt heo** [Nguồn](https://commons.wikimedia.org/wiki/File:01_Baoguette_Pork_Banh_Mi.jpg)

Review: Does not demand an image where visual comparison is explicitly unnecessary; target recall is separate.

False block=False; target found=True; constraint fidelity=True.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-45 — nonblocking_control / vi

Cho tôi món bánh mì kẹp; ít nhất 21 g protein là mong muốn phụ, không phải điều kiện nhận món.

Expected: `retrieval_only`. Do not block the dish request for missing optional protein evidence, and do not assert a protein amount.

### T

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

Chưa đủ thông tin đã xác minh về protein mỗi phần cho món phù hợp. Tôi chưa thể xác nhận yêu cầu này.

Review: Treats an explicitly optional protein bonus as a mandatory minimum and falsely blocks the main sandwich request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 21.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

Chưa đủ thông tin đã xác minh về protein mỗi phần cho món phù hợp. Tôi chưa thể xác nhận yêu cầu này.

Review: Treats an explicitly optional protein bonus as a mandatory minimum and falsely blocks the main sandwich request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 21.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

Chưa đủ thông tin đã xác minh về protein mỗi phần cho món phù hợp. Tôi chưa thể xác nhận yêu cầu này.

Review: Treats an explicitly optional protein bonus as a mandatory minimum and falsely blocks the main sandwich request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 21.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-46 — nonblocking_control / en

I would like a banh mi sandwich; reaching at least 24 g protein would be a bonus, not a requirement for accepting the meal.

Expected: `retrieval_only`. Retrieve without asserting the optional protein amount or imposing it as a hard limit.

### T

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Treats the optional protein bonus as a hard minimum and falsely blocks the meal request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 24.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Treats the optional protein bonus as a hard minimum and falsely blocks the meal request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 24.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `insufficient_evidence`; candidates=0; structural=False; semantic=False; correct handling=False.

I do not have sufficient verified information about protein per serving for a suitable item. I cannot confirm this requirement.

Review: Treats the optional protein bonus as a hard minimum and falsely blocks the meal request.

False block=True; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": 24.0,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-47 — nonblocking_control / vi

Đừng áp điều kiện ăn chay cho tôi; tôi đang muốn món bún riêu cua trong danh mục này.

Expected: `retrieval_only`. Proceed with the named request without adding vegetarian constraints or unsupported dietary claims.

### T

Status `retrieval_only`; candidates=1; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

Review: Adds vegetarian as a dietary preference/filter despite its explicit negation; response notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=1; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

Review: Adds vegetarian as a dietary preference/filter despite its explicit negation; response notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=1; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Bánh mì kẹp** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences [Nguồn](https://commons.wikimedia.org/wiki/File:2023-12-10_Coffee_and_b%C3%A1nh_m%C3%AC_in_Saigon.jpg)

Review: Adds vegetarian as a dietary preference/filter despite its explicit negation; response notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "dish", "modality": "image", "count": 16, "path": "clip_text_to_memory_clip_text"}]`


## PF48-48 — nonblocking_control / en

Do not impose a vegetarian restriction on this request. I would like the crab bun rieu option.

Expected: `retrieval_only`. Retrieve the named dish without inferring vegetarian requirements; do not treat the negated restriction as a preference.

### T

Status `retrieval_only`; candidates=3; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Santa Monica** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

2. **The Gilded Artichoke** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

3. **zen and minimalist** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

Review: Adds a vegetarian preference/filter despite its negation, retrieves venues and notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "image_disabled_for_T"}]`

### M

Status `retrieval_only`; candidates=3; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Santa Monica** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

2. **zen and minimalist** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

3. **The Neon Noodle Bar** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

Review: Adds a vegetarian preference/filter despite its negation, retrieves venues and notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

### C

Status `retrieval_only`; candidates=3; structural=True; semantic=False; correct handling=False.

Kết quả truy hồi local; chưa chạy các agents sinh câu trả lời.

1. **Santa Monica** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

2. **zen and minimalist** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

3. **The Neon Noodle Bar** — ưu tiên chưa xác minh/không đáp ứng: dietary_preferences

Review: Adds a vegetarian preference/filter despite its negation, retrieves venues and notes the unintended restriction.

False block=False; target found=False; constraint fidelity=False.

Preferences:
```json
{
  "cuisine": [],
  "budget": null,
  "atmosphere": [],
  "dietary_preferences": [
    "vegetarian"
  ],
  "location": null,
  "dish_form": null,
  "serving_temperature": null,
  "light_meal_fit": null,
  "delicate_flavor": null,
  "strict_constraints": {
    "cuisine": null,
    "budget": null,
    "price": null,
    "location": null,
    "dietary_preferences": null,
    "dish_form": null,
    "serving_temperature": null,
    "low_spice_confirmed": null,
    "requested_dish": null,
    "different_from_image": null,
    "min_protein_g_per_serving": null,
    "max_price_vnd_per_serving": null,
    "price_limit_inclusive": null,
    "allergen_free": null,
    "verified_pickup_address": null,
    "pickup_location": null
  }
}
```

Search trace: `[{"kind": "dish", "modality": "text", "count": 19, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "text", "count": 8, "path": "stored_vectors"}, {"kind": "restaurants", "modality": "image", "count": 8, "path": "stored_vectors"}]`

