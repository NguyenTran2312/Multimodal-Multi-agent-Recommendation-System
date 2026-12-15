# Version-scoped recipe evidence

Three factual recipe profiles represent existing dish concepts. They are additional dish records in the existing normalized input, not new concepts or agents. The catalog now has **19 dish records / 14 concepts: 16 photo variants and 3 recipe-version profiles**. Profiles have no image paths; the real-image gallery remains the original 16 licensed Commons photos.

| Profile | Concept | Source and evidence location | Supported facts |
| --- | --- | --- | --- |
| recipe_profile_01 | pho_bo | [Wikibooks revision 4518483](https://en.wikibooks.org/w/index.php?title=Cookbook:Ph%E1%BB%9F_B%C3%B2_%28Vietnamese_Beef_Noodle_Soup%29&oldid=4518483), Ingredients / Serving and Procedure 4–5 | Noodle soup served with hot broth immediately |
| recipe_profile_03 | bun_bo_hue | [CHIN-SU Kitchen Team](https://chinsu.com/blog/bun-bo-hue-recipe), Ingredients and Step 11: Assemble the Bowl | Noodle soup with hot broth, served immediately |
| recipe_profile_10 | goi_cuon_tom_thit | [CHIN-SU Kitchen Team](https://chinsu.com/blog/goi-cuon-recipe), introduction / What Is Goi Cuon / serving | Shrimp-and-pork rolls served at room temperature, described as a light meal |

`profiles.json` stores checked timestamps, source references/sections, fetch SHA-256 and each profile's assertions. Wikibooks contributors are attributed through the exact revision link; the two CHIN-SU sources are attributed to their Kitchen Team. Only short, independently worded factual summaries/assertions and citations are retained. No CHIN-SU article prose, ingredient quantities, recipe steps or images are redistributed. No extra photos were downloaded.

Assertions are scoped to the named **recipe_version**. They do not establish the temperature, ingredients, light-meal fit or recipe of any Commons photograph. All 16 Commons records retain unknown serving temperature. Delicate flavor and verified low spice remain unknown in all three profiles; optional chili or clear-looking broth is not evidence of those claims.

The original 16-record input is preserved in `dishes_before_profiles.jsonl`. `scripts/add_recipe_evidence.py` rechecks the three sources and rebuilds the normalized input from that baseline plus these profiles, without accumulating duplicate IDs. The normal `scripts/build_index.py` indexes the records with the same models/collections. Active form/temperature/low-spice assertions are scalar metadata, so the existing Chroma filter path can enforce positive evidence; missing metadata does not satisfy a hard constraint.
