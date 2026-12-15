# Frozen dev10 v1

The user approved the 70 visual judgments/criteria and retained DEV-07 recipe=2 separately. The new freeze contains those 70 user-approved visual labels and 70 existing assistant evidence-based text labels, preserving their different provenance. It is not held-out or independent blind annotation.

- [Bundle manifest](frozen_v1/manifest.json), SHA-256 `24a9fa3ac7ed6cc744f679fcf140eb0f7af5bce05f10557481817a926fd549e4`.
- [Approved frozen visual qrels](frozen_v1/qrels_visual.json), [existing frozen text qrels](frozen_v1/qrels_text.json), [separate recipe label](frozen_v1/separate_recipe_label.json).
- [Candidate pools](frozen_v1/candidate_pools.json), [inputs](frozen_v1/cases.json), exact original proposal/evidence snapshots in the bundle.
- [All-ten results](frozen_run_v1/results.json), [run inputs](frozen_run_v1/runtime_inputs.json), [run log](frozen_run_v1.log), [tests](frozen_run_v1_tests.log).
- [Vietnamese evaluation report](../../docs/review/DEV10_FROZEN_V1_EVALUATION_REPORT.md).

Main evaluation restricts the query candidate pool to the frozen representatives BEFORE ranking, using read-only Chroma metadata filters; production/index are unchanged. Separate full-gallery diagnostics leave new variants unjudged. No cross-variant label transfer, no U→0, no oracle identity in main inputs, no complete-ten aggregate metric. DEV-06 confirmation control and DEV-07 recipe label are outside main metrics.

The immutable bundle is verified by `scripts/freeze_dev10.py`; do not edit it after approval. Evidence/label changes belong in a new version. Historical proposals and previous evaluation artifacts remain preserved.
