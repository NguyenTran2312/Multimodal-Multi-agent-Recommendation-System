# DEV-03 fix — frozen v1 unchanged

Read [the before/after report](../../../docs/review/DEV03_FIX_AND_DEV10_COMPARISON.md).

- `before_results.json`: exact copy of the previous all-ten frozen baseline; never overwritten.
- `after_run/results.json`: real post-fix results for all ten cases in both frozen-representative and full-gallery protocols.
- `after_run/comparison.json`: before/after IDs, labels, status and metrics; only DEV-03 changes.
- `final_form_policy.json`: generic image-only food-form policy using the existing CLIP model. No dish names, case IDs or labels are given to production inference.
- `form_policy.json`, `diagnosis.json`, `prompt_agreement_diagnosis.json`: development diagnostics, including the rejected fixed cosine-gap heuristic; not final runtime policy.
- `initial_export_error.log`: preserved log of an export naming error, corrected before the successful complete rerun.

DEV-03 changes `[2,0,0]` to `[2]`. P@3 remains 1/3 under its fixed denominator; nDCG/Recall/MRR remain 1. The other nine ranked outcomes/statuses, 18 U qrels, separate DEV-07 recipe label and full-gallery DEV-05 unjudged variant are unchanged. No ten-case aggregate metric is claimed.

Code/source hashes, unchanged index fingerprint and frozen-manifest reference are in post-fix results. Test log: [168 tests](../dev03_fix_tests.log). All costs remain zero paid API calls; graph, agents, models, fusion weights and persistent catalog/index are unchanged.
