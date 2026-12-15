# Approved 10 dev cases — current-catalog evidence evaluation

**Latest — DEV-03 fix, labels still frozen v1:** [before/after report](../../docs/review/DEV03_FIX_AND_DEV10_COMPARISON.md), [all-ten post-fix results](dev03_fix/after_run/results.json). DEV-03 now returns only Bánh xèo=2; the two zero-label suggestions are removed. Other nine outcomes are unchanged in both evaluation protocols; U and clarification/evidence gaps remain explicit.

**Current — frozen v1:** the user approved the visual criteria/70 labels, with DEV-07 recipe=2 kept separate. [Freeze details](FROZEN_V1.md), [all-ten evaluation](../../docs/review/DEV10_FROZEN_V1_EVALUATION_REPORT.md), [results](frozen_run_v1/results.json). Six cases return rankings, DEV-06 needs confirmation, DEV-07/09 abstain for missing evidence and DEV-10 is closed-catalog no-match. Main ranking metrics are available only where qrels are complete; no ten-case aggregate is claimed.

**Archived proposal:** [DEV-03–07 visual relevance/evidence proposal](../../docs/review/DEV_VISUAL_RELEVANCE_PROPOSAL.md). Its original draft wording/files are preserved as history; approved immutable copies and approval provenance are in `frozen_v1/`. Earlier results below are historical.

**Pipeline update (2026-12-14):** image/combined input is now wired through the same graph and UI. [Real local results](image_pipeline/results.json) and [pipeline report](../../docs/review/DEV_IMAGE_PIPELINE_REPORT.md): DEV-03/04/05 return candidates, DEV-06 asks for image-concept confirmation, DEV-07 abstains for missing same-version visual/temperature evidence. Free mode stops after the existing retrieval node; conversational agents were not run. Earlier feasibility artifacts below remain historical.

**Image preparation update (2026-12-14):** DEV-03–07 now have five independent, licensed query photos in [image_queries](image_queries/README.md), with [prepared inputs](image_queries/prepared_cases.json). The real CLIP → gallery component probe ran for all five, but full app/workflow remains `NOT_RUN_UNSUPPORTED_IMAGE_INPUT`; see [feasibility report](../../docs/review/DEV_IMAGE_QUERY_FEASIBILITY_REPORT.md). Original definitions/results below remain historical; their image placeholders are not the current prepared asset paths.

**Latest:** recipe evidence and text-query fixes are evaluated by `scripts/evaluate_dev_text_repair.py`; see [repair results](repair/results.json) and [repair report](../../docs/review/DEV_TEXT_REPAIR_REPORT.md). The original files below remain the historical 16-photo baseline. Their evaluator intentionally assumes that old snapshot and should not be used to overwrite the baseline after adding recipe profiles.

Read [the report](../../docs/review/DEV10_EVALUATION_REPORT.md) first. This run covers **5 runnable text cases**. Five image/combined cases remain **NOT_RUN**, because their approved independent query images are placeholders and the runtime has no image/combined input path.

Artifacts:

- `approved_design.md`: original cases, rubric, and later recipe-scope clarification recovered from this chat. Exact queries retained.
- `cases.json`: machine-readable definitions and missing prerequisites.
- `candidate_evidence.json`: evaluation-only, per-concept source/visual evidence and unknown fields for the existing Commons variants. It is not added to production catalog/index metadata.
- `judgments.json`: 70 assistant-assisted, evidence-based current-snapshot judgments; 70 image-query slots explicitly blocked with null labels, not U. These are not user-reviewed human ground truth or qrels for the missing recipe versions.
- `results.json` and `run.log`: real retrieval candidates, per-candidate judgments, missing-evidence notes and metrics exclusions.
- `tests.log`: 114 tests passed; grading rules and metric exclusions have dedicated tests.

Run from the checkout root:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
.\.venv\Scripts\python.exe -B evaluation\dev10\evaluate.py
```

MiniLM and CLIP use cached real weights; Chroma is opened without rebuild. No OpenAI preference extraction, agent generation or paid web search is invoked. Manual `UserPreferences()` is explicitly empty because the schema lacks form, serving temperature, low-spice confirmation and exact requested-concept fields. The original queries reach the existing retrieval path unchanged. Those unsupported requirements are judged afterward; this run does not claim the final LLM application was evaluated.

Rubric: 2 = fully supported main need/all hard constraints; 1 = main need supported, soft preferences unsupported/mismatched; 0 = confirmed main/hard mismatch; U = evidence missing for main/hard requirements. Known mismatches take precedence over other unknowns. Unknown soft information can yield 1. Missing query input blocks the case, not the candidate relevance label.

Recipe scope remains a gap for DEV-01/02/08: approved recipe profiles are not linked to the current Commons candidates. External serving evidence cannot be transferred to every photograph or concept variant. Therefore any computed DEV-02 ranking metrics are current-snapshot diagnostics only, not a completed evaluation under the approved recipe-profile scope. No aggregate score across 10 cases is reported.

Held-out cases, source code, normalized input, index contents and architecture are unchanged. Judgment rules/evidence are written before fetching rankings in each run; the labels still need user review before use as authoritative ground truth.
