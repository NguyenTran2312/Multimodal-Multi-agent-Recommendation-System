# DEV-03–07 visual relevance proposal — NOT APPROVED

Read [the Vietnamese proposal](../../../docs/review/DEV_VISUAL_RELEVANCE_PROPOSAL.md) for criteria, the full 14 × 5 matrix and approval scope.

- `proposed_judgments.json`: 70 draft labels; never loaded by production retrieval. Prior dev rankings have been seen; these are not blind, independent human or held-out annotations.
- `candidate_evidence.json`: one designated existing photo variant per concept, with source/path/checksum and evidence gaps.
- `dev07_recipe_evidence.json`: newly checked same-recipe written presentation evidence, plus a separate conditional recipe label 2. No temperature assertion is transferred to any Commons photograph. Article-image pixels/redistribution rights are not verified; no article image is downloaded/indexed.
- `gallery_review.jpg`: diagnostic contact sheet, resized only. Each photo retains the license and author attribution in [gallery manifest](../../../data/pilot_commons/manifest14.json) and [ATTRIBUTION14](../../../data/pilot_commons/ATTRIBUTION14.md); this is not a blanket new license for the photographs. Queries retain [their separate attribution](../image_queries/ATTRIBUTION.md).

Current-photo matrix: 44 zeros, 18 twos, 3 ones, 5 U. The conditional recipe label is outside those 70 pairs. No grading metrics are computed on an unapproved proposal. No source production, normalized catalog or index is changed. No paid APIs or extra agents are used.

The builder `scripts/prepare_visual_judgment_proposal.py` only verifies the cited recipe page and writes the proposal artifacts; it does not call embedding models or ranking code. Its manually authored labels require user approval before any evaluation freeze.
