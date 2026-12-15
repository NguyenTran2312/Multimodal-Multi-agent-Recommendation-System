# Commons pilot — 14 approved concepts

**Active catalog update:** the 16 Commons photos below remain unchanged. Three separately scoped [recipe profiles](../recipe_profiles/README.md) add text records, making **19 dish records / 14 concepts / 16 images**. Current five-text-case evaluation: `python scripts/evaluate_dev_text_repair.py`; see [repair report](../../docs/review/DEV_TEXT_REPAIR_REPORT.md). Older result files below describe earlier snapshots.

Latest name-lookup fix: [paired before/after results](vi_lookup_comparison.json) and [diagnosis report](../../docs/review/VI_LOOKUP_FIX_REPORT.md). On the same data and existing index, VI name lookups improve from 10/14 to 14/14; EN remains 14/14. The older run_results14.json is preserved as the pre-fix baseline. Run `python scripts/compare_vi_lookup.py` to repeat the paired checks against the captured baseline; `diagnose_vi_lookup.py` was used before the fix and should not overwrite that historical snapshot.

The active dataset contains **16 photos / 16 image-level records / 14 concepts**, totaling **19,760,001 bytes**. Fourteen files are originals, and two are standard 960px Wikimedia thumbnails. See [ATTRIBUTION14.md](ATTRIBUTION14.md) for each author, source, license and modification notice. Licenses: CC0, CC BY, CC BY-SA, and one author-declared public-domain work with captured PD-self evidence.

| Concept | Photos |
| --- | --- |
| Phở bò | 2 |
| Phở gà | 1 |
| Bún bò Huế | 1 |
| Bún riêu cua | 1 |
| Hủ tiếu Nam Vang nước | 1 |
| Mì Quảng | 1 |
| Cao lầu | 1 |
| Bún chả | 1 |
| Bún thịt nướng | 1 |
| Gỏi cuốn tôm thịt | 1 |
| Bánh cuốn nhân thịt | 1 |
| Bánh xèo | 1 |
| Cơm tấm sườn | 1 |
| Bánh mì kẹp | 2 |

[catalog14.json](catalog14.json) holds canonical names, aliases and scope boundaries. [manifest14.json](manifest14.json) records source URLs, authors, rights, downloaded-file hashes, dimensions and resize notices. Source API responses are preserved under discovery/, including the revision containing the hu tieu photographer's PD-self declaration. [visual_review14.json](visual_review14.json) records assistant inspection of all 16 photos. Search results that failed the intended identity/scope were not acquired.

The active input is ../normalized/dishes.jsonl, validated against the existing FoodDocument schema. Each photo has an individual ID and a concept_id for grouping recommendations. Ingredients are partial, asset-specific assertions with ingredients_complete=false and per-property evidence. Fifteen variants have evidence of animal ingredients and vegetarian=false; one banh mi's fillings remain unknown. **No record is positively verified vegetarian or vegan.** Price, restaurant location, complete ingredients, allergens and serving temperature remain unknown. Source photo locations are not restaurant-offer assertions.

Run from the checkout root:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B scripts\run_catalog14.py
.\.venv\Scripts\python.exe -B scripts\run_catalog14.py --verify-persistence
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

The run uses the existing build_index() and retrieve_candidates() with cached real MiniLM/CLIP models and Chroma. Preferences are manual structured fixtures; no OpenAI/Tavily calls are made. [run_results14.json](run_results14.json) contains all candidates, timings, dietary checks, concept-dedup comparisons and model devices. [persistence14.json](persistence14.json) verifies the index from a separate process. Name lookups and indexed-image self-retrieval are integration diagnostics, not the approved 40-case relevance study or held-out accuracy.

scripts/acquire_catalog14.py reproduces acquisition from the reviewed fixed selection and cached source metadata. Original-file size/SHA-1 is checked against Commons. Thumbnails have separate local SHA-1/SHA-256, recorded original-source SHA-1 and resize notices. Metadata discovery is bounded, cached and respects rate limits; results require identity/license review before acquisition. Standard thumbnail guidance: [MediaWiki](https://www.mediawiki.org/wiki/Common_thumbnail_sizes).

The existing builder also indexes eight restaurant and eight recipe demo records in separate collections; their image channels use caption/text embeddings. Licensing evidence here applies to the 16 added Commons assets. The unchanged conversational runtime requires OpenAI for preference extraction and agent generation and has not been invoked in this zero-cost run.

The checkout's private .venv reuses pre-existing heavyweight packages read-only through pilot_shared.pth from FinAgent; missing dependencies were installed only into this checkout. See [environment.json](environment.json) for versions. This machine-specific reuse must be replaced by an independent install elsewhere. Model revisions are in models.json; weights remain in ignored .cache and the index in ignored data/chroma.

Historical four-photo artifacts remain in manifest.json, ATTRIBUTION.md, dishes_baseline4.jsonl, run_results.json and persistence_check.json. They describe the initial pilot, not the active 14-concept dataset.
