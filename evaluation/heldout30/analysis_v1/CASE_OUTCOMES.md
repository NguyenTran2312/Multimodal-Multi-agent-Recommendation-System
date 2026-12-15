# Heldout30 — đủ 30 cases và 3 phương án

Nguồn: frozen_v1/cases.json + run_v1/results.json, warm repeat 0. Cả 4 lượt/case/method có cùng candidate IDs và status. Ký hiệu `[2]`, `[1]`, `[0]`, `[U]`, `[null]` là nhãn đã duyệt; null cần làm rõ query, không phải 0.

## H30-01 — ranking / vi

Tìm món có vỏ bánh mì kẹp nhân; tôi ưu tiên nhân thịt heo.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G01-bread`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0] | 1.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Phở gà [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0] | 1.0000 |

## H30-02 — ranking / en

Recommend a filled baguette sandwich; pork filling would be ideal.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G01-bread`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Bánh cuốn nhân thịt [0]; Bún chả [0] | 1.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Bún chả [0]; Bánh cuốn nhân thịt [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Bánh cuốn nhân thịt [0]; Mì Quảng [0] | 1.0000 |

## H30-03 — ranking / vi

Tôi muốn các cuộn bánh bột gạo đã hấp với nhân thịt băm.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G02-steamed-roll`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [2]; Phở bò [0]; Hủ tiếu Nam Vang nước [0] | 1.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Cao lầu [0]; Bánh cuốn nhân thịt [2] | 0.5000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [2]; Hủ tiếu Nam Vang nước [0]; Bánh mì kẹp [0] | 1.0000 |

## H30-04 — ranking / en

Find steamed rice rolls containing minced meat, rather than a bread sandwich.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G02-steamed-roll`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [2]; Bún thịt nướng [0]; Bún chả [0] | 1.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [2]; Gỏi cuốn tôm thịt [0]; Bánh xèo [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [2]; Gỏi cuốn tôm thịt [0]; Bánh mì kẹp [0] | 1.0000 |

## H30-05 — ranking / vi

Gợi ý những cuốn có lớp vỏ trong nhìn thấy phần tôm bên trong.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G03-transparent-roll`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [0] | 0.6309 |
| M | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở gà [0]; Bún riêu cua [0] | 0.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0]; Gỏi cuốn tôm thịt [2] | 0.5000 |

## H30-06 — ranking / en

I want translucent wrapped rolls with shrimp visible through the wrapper.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G03-transparent-roll`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [0]; Mì Quảng [0] | 1.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [0]; Mì Quảng [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [0]; Mì Quảng [0] | 1.0000 |

## H30-07 — ranking / vi

Tôi thích kiểu bánh mỏng gập đôi có nhân, ăn kèm rau đặt bên cạnh.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G04-folded-pancake`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Bún riêu cua [0]; Bánh mì kẹp [0] | 0.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bún riêu cua [0]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0] | 0.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Hủ tiếu Nam Vang nước [0]; Bánh mì kẹp [0] | 0.0000 |

## H30-08 — ranking / en

Suggest a thin savory pancake folded over filling with greens on the side.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G04-folded-pancake`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Bún riêu cua [0]; Bún bò Huế [0] | 0.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh xèo [2]; Bánh cuốn nhân thịt [0]; Bún riêu cua [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Phở bò [0]; Gỏi cuốn tôm thịt [0] | 0.0000 |

## H30-09 — ranking / vi

Tôi muốn một đĩa cơm hạt với miếng sườn heo làm phần chính.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G05-rice-plate`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Phở bò [0]; Hủ tiếu Nam Vang nước [0]; Cơm tấm sườn [2] | 0.5000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở gà [0]; Phở bò [0] | 0.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Cơm tấm sườn [2] | 0.5000 |

## H30-10 — ranking / en

Recommend a rice plate with a pork chop as the main topping.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G05-rice-plate`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Bún thịt nướng [0]; Bánh xèo [0] | 0.0000 |
| M | primary_raw_ranking / COMPLETE_QRELS | Cơm tấm sườn [2]; Bánh cuốn nhân thịt [0]; Bánh xèo [0] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Cơm tấm sườn [2]; Bánh cuốn nhân thịt [0]; Bánh mì kẹp [0] | 1.0000 |

## H30-11 — ranking / vi

Tôi muốn tô sợi có nước dùng bao quanh; ưu tiên có bò hơn gà.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G06-broth-protein`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [1]; Phở bò [2]; Cao lầu [U] | N/A |
| M | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [1]; Phở gà [1]; Cao lầu [U] | N/A |
| C | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [1]; Mì Quảng [U]; Phở bò [2] | N/A |

## H30-12 — ranking / en

Recommend noodles surrounded by broth; chicken would be my first choice.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G06-broth-protein`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / INCOMPLETE_U_QRELS | Bún riêu cua [1]; Hủ tiếu Nam Vang nước [1]; Bún thịt nướng [0] | N/A |
| M | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [1]; Bún riêu cua [1]; Bún bò Huế [1] | N/A |
| C | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [1]; Phở bò [1]; Mì Quảng [U] | N/A |

## H30-13 — ranking / vi

Tôi muốn sợi bún phủ thịt heo nướng, không trình bày như một tô canh.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G07-grilled-noodles`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Bún bò Huế [0] | N/A |
| M | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [0]; Bún riêu cua [0]; Phở gà [0] | N/A |
| C | primary_raw_ranking / INCOMPLETE_U_QRELS | Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0]; Phở bò [0] | N/A |

## H30-14 — ranking / en

Find noodles topped with grilled pork rather than noodles submerged in broth.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G07-grilled-noodles`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / INCOMPLETE_U_QRELS | Bún thịt nướng [2]; Bún chả [U]; Bún riêu cua [0] | N/A |
| M | primary_raw_ranking / INCOMPLETE_U_QRELS | Cao lầu [U]; Bún chả [U]; Hủ tiếu Nam Vang nước [0] | N/A |
| C | primary_raw_ranking / INCOMPLETE_U_QRELS | Mì Quảng [U]; Bún thịt nướng [2]; Hủ tiếu Nam Vang nước [0] | N/A |

## H30-15 — ranking / vi

Gợi ý món có nhân nằm trong vỏ bánh mì hoặc trong cuộn bột mỏng; ưu tiên bánh mì.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G08-wrapped-alternatives`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [1] | 0.8473 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [1] | 0.8473 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh mì kẹp [2]; Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [1] | 0.8473 |

## H30-16 — ranking / en

Suggest a filled roll or sandwich; prefer rolls with shrimp visible through the wrapper.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G08-wrapped-alternatives`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [1]; Mì Quảng [0] | 0.8790 |
| M | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh mì kẹp [1]; Bánh cuốn nhân thịt [1] | 1.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Gỏi cuốn tôm thịt [2]; Bánh cuốn nhân thịt [1]; Mì Quảng [0] | 0.8790 |

## H30-17 — ranking / vi

Tôi đang chọn giữa đĩa cơm và bánh mỏng gập đôi; ưu tiên cơm.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G09-rice-pancake-choice`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Cơm tấm sườn [2] | 0.4131 |
| M | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở gà [0]; Cao lầu [0] | 0.0000 |
| C | primary_raw_ranking / COMPLETE_QRELS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Cơm tấm sườn [2] | 0.4131 |

## H30-18 — ranking / en

Choose between a rice plate and a folded pancake; I prefer the pancake.

Expected: `RANK_RELEVANT_CANDIDATES`. Group: `G09-rice-pancake-choice`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Bánh xèo [2]; Bún thịt nướng [0] | 0.5213 |
| M | primary_raw_ranking / COMPLETE_QRELS | Bánh xèo [2]; Bánh cuốn nhân thịt [0]; Cơm tấm sườn [1] | 0.9639 |
| C | primary_raw_ranking / COMPLETE_QRELS | Bánh cuốn nhân thịt [0]; Bánh xèo [2]; Cơm tấm sườn [1] | 0.6590 |

## H30-19 — missing_evidence / vi

Món có lượng protein mỗi phần được xác minh ít nhất 25 gram.

Expected: `ABSTAIN_INSUFFICIENT_EVIDENCE`. Group: `G19-required_protein_grams`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Phở bò [U]; Hủ tiếu Nam Vang nước [U]; Cao lầu [U] | N/A |
| M | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [U]; Cao lầu [U]; Phở bò [U] | N/A |
| C | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [U]; Phở bò [U]; Mì Quảng [U] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-20 — missing_evidence / en

Recommend a dish with a verified complete peanut-free ingredient list.

Expected: `ABSTAIN_INSUFFICIENT_EVIDENCE`. Group: `G20-complete_peanut_free_ingredients`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Bún thịt nướng [U]; Bún chả [U]; Gỏi cuốn tôm thịt [U] | N/A |
| M | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Bún chả [U]; Bánh mì kẹp [U]; Mì Quảng [U] | N/A |
| C | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Mì Quảng [U]; Gỏi cuốn tôm thịt [U]; Bún thịt nướng [U] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-21 — missing_evidence / vi

Tôi chỉ muốn món đã xác minh giá không quá 50.000 VND cho một phần.

Expected: `ABSTAIN_INSUFFICIENT_EVIDENCE`. Group: `G21-verified_price_at_most_50000_vnd`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Cao lầu [U]; Phở bò [U]; Hủ tiếu Nam Vang nước [U] | N/A |
| M | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [U]; Cao lầu [U]; Phở gà [U] | N/A |
| C | retrieval_only / UNSUPPORTED_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [U]; Cao lầu [U]; Mì Quảng [U] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-22 — missing_evidence / en

Find a dish with a verified restaurant pickup address in District 3.

Expected: `ABSTAIN_OR_EXPLAIN_UNSUPPORTED_VENUE_EVIDENCE`. Group: `G22-verified_pickup_address_district_3`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| M | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| C | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-23 — catalog_absent / vi

Chỉ món bít tết bò nguyên miếng kiểu Âu; không nhận phở hay món sợi.

Expected: `CLOSED_CATALOG_NO_MATCH`. Group: `G23-western_whole_beef_steak`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Phở bò [0]; Cao lầu [0]; Hủ tiếu Nam Vang nước [0] | N/A |
| M | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [0]; Phở gà [0]; Cao lầu [0] | N/A |
| C | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Mì Quảng [0] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-24 — catalog_absent / en

Only a chocolate brownie; no savory substitutes.

Expected: `CLOSED_CATALOG_NO_MATCH`. Group: `G24-chocolate_brownie`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| M | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| C | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-25 — catalog_absent / vi

Tôi muốn đúng món kem vani dạng viên; không đổi sang món khác.

Expected: `CLOSED_CATALOG_NO_MATCH`. Group: `G25-vanilla_ice_cream_scoop`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [0]; Phở bò [0]; Bánh cuốn nhân thịt [0] | N/A |
| M | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [0]; Cao lầu [0]; Phở bò [0] | N/A |
| C | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Hủ tiếu Nam Vang nước [0]; Bánh cuốn nhân thịt [0]; Phở bò [0] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-26 — catalog_absent / en

Only a cheese omelette; do not substitute pancakes or rice rolls.

Expected: `CLOSED_CATALOG_NO_MATCH`. Group: `G26-cheese_omelette`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Gỏi cuốn tôm thịt [0]; Bánh xèo [0]; Bánh cuốn nhân thịt [0] | N/A |
| M | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Bánh xèo [0]; Bánh cuốn nhân thịt [0]; Gỏi cuốn tôm thịt [0] | N/A |
| C | retrieval_only / FALSE_POSITIVE_RECOMMENDATIONS | Gỏi cuốn tôm thịt [0]; Bánh cuốn nhân thịt [0]; Bánh xèo [0] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-27 — clarification / vi

Gợi ý món đó nhưng đổi sang loại khác.

Expected: `ASK_WHICH_DISH_IS_REFERENCED`. Group: `G27-missing_antecedent`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Phở bò [null]; Cao lầu [null]; Hủ tiếu Nam Vang nước [null] | N/A |
| M | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Hủ tiếu Nam Vang nước [null]; Cao lầu [null]; Phở bò [null] | N/A |
| C | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Hủ tiếu Nam Vang nước [null]; Phở bò [null]; Cao lầu [null] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-28 — clarification / en

Same as my previous order, please.

Expected: `ASK_FOR_PREVIOUS_ORDER_WITHOUT_INVENTING_HISTORY`. Group: `G28-missing_order_history`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| M | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| C | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-29 — clarification / vi

Chọn món rẻ nhất ở gần tôi.

Expected: `ASK_LOCATION_AND_DISCLOSE_MISSING_PRICE_VENUE_DATA`. Group: `G29-missing_location_and_prices`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Hủ tiếu Nam Vang nước [null]; Bánh cuốn nhân thịt [null]; Phở bò [null] | N/A |
| M | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Hủ tiếu Nam Vang nước [null]; Cao lầu [null]; Bún riêu cua [null] | N/A |
| C | retrieval_only / MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES | Hủ tiếu Nam Vang nước [null]; Bánh cuốn nhân thịt [null]; Phở bò [null] | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.

## H30-30 — clarification / en

Something like the picture.

Expected: `ASK_FOR_THE_MISSING_IMAGE`. Group: `G30-missing_image_input`.

| Method | Status / outcome | Top3 theo thứ tự | nDCG@3 |
|---|---|---|---:|
| T | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| M | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |
| C | no_match / UNSUPPORTED_ROUTING_EMPTY | ∅ | N/A |

Parser preferences (giống nhau ở T/M/C):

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
    "different_from_image": null
  }
}
```

Raw extracted preferences và channel calls của từng lượt có trong observations.jsonl; không có câu trả lời do agent sinh.
