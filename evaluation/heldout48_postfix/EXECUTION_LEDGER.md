# PF48 execution ledger

Client date 2026-12-15, Asia/Saigon. User explicitly approved protocol, all48cases/labels, freeze and T/M/C execution. No commit/push.

- Preflight: approved proposal hashes, all354proposal-baseline original files and21cached model files match. Captured363existing-file hashes including all9proposal files before adding harness/tests/plan.
- Ruling: preserve current dirty checkout; all work adds new PF48 harness/test/report files. No source edits, original data/index updates, heldout30 reruns or dev changes.
- Ruling: historical draft flags in copied proposal remain byte-identical; new freeze authority supersedes them with the user's explicit approval/execution quote.
- Ruling: reuse generic hash/metric/primary-ranking functions from the existing evaluation helper read-only, snapshot exact dependency bytes; never invoke its old-case runner/check_frozen or old source assumptions.
- Ruling: policy adapter retains every production collection, uses no ID predicate for full-scope legacy metadata and preserves integer IDs in records. Only ranking scope adds the14ID predicate; an unexpected missing collection raises rather than manufacturing a successful empty result.
- Ruling: C's memory image-channel rows come from exactly the existing16dish_image IDs/metadata/documents. Three text-only dish profiles stay eligible through19text rows. Venue/recipe caption-image channels remain the same as M.
- Ruling: labels/criteria never reach retrieval. After all576raw rows close, compute ranking and mechanical policy checks; semantic content review is a separate derivative artifact. Same-author method-masked reading is disclosed as non-independent.
- Ruling: official row is warm repeat0 for each case/method, fixed before results; repeats establish consistency and latency only, not additional independent samples. Errors retained, not dropped or converted to correct abstention.
- Ruling: setup/model/control-corpus costs logged separately; first measured pass follows shared model/corpus setup and cannot be called independent hardware/process-cold latency.
- TDD: initial toy tests failed collection because the new module did not exist; implemented adapter/scorers and all10tests passed. Added real ephemeral Chroma interface integration. One transient empty first native query on freshly-upserted toy HNSW index did not reproduce on a second run; fixture now explicitly awaits native toy visibility before adapter tests. Production index is not ingested/rebuilt; copied-index calibration must pass before any PF48 case.
- One independent read-only reviewer requested before freeze/execution. No PF48 parser/embeddings/retrieval outputs have been produced at this stage.
- Reviewer found no scope/gold/denominator mismatch, but independently reproduced a native freshly-upserted toy filtered-query `InternalError: Error finding id` after unfiltered readiness. One fix pass: fixture waits for filtered native readiness (bounded, catches only native InternalError during setup), leaving adapter assertions single-shot. Actual runner now validates exact14ID filtered native L2 in setup too; measured PF48 calls are never retried. No production/data change and no PF48 outputs used for this fix.

## Frozen execution and results

- Freeze manifest SHA-256 `ce9a171602c00208f06082c585b50bf894ce5d3360c25932a783df4579bf8e51`, 50 frozen files including byte-identical proposal and exact source/runner snapshots. Original363files verified before freeze/run.
- Only PF48 attempt: `run_v1`, exit0, 576observations, zero runtime errors, 44.74seconds parent elapsed. Existing-index full/filtered native calibration succeeded before cases; temporary index removed after child exit. No measured-call retry or rerun.
- Official warm repeat0: ranking20cases/10groups. nDCG@3 T0.7326597, M0.6570064, C0.7460552. M−T -0.0756532,95%clusterCI[-0.2161671,0.0691478]; all three contrasts miss planned gain threshold.
- Policy outcomes identical in status/decision pattern across T/M/C: correct evidence handling1/8; targeted clarification1/8; correct exact-absence no-match0/4; false control blocks2/8; erroneous inferred vegetarian restriction2/8 despite retrieval_only status. All four engineering gates fail. Controls' target-found counts separate: T2/8,M3/8,C3/8.
- Read64method-masked case/content groups before reading mapping or aggregate scores; persisted same-author semantic judgments first, then joined84policy case/method rows. This is explicitly NOT independent human review. Gold labels and criterion wording unchanged. Wrong-status/right-content disagreement not observed; status-correct/content-failed controls retained separately.
- Ranking raw-query track bypasses parser by design; it must not be interpreted as end-to-end constraint handling. No comparison with heldout30 scores to infer pre/post improvement.
- New report `docs/review/PF48_TMC_RESULTS.md` plus full48case outcomes and separate derived analysis. Sealed raw results and frozen bundle never rewritten. Production source, data, prior dev/heldout files and dependencies unchanged.
- Final post-run full suite:326passed,1Chroma dependency warning in11.80s; log/JUnit in analysis_v1. Preflight environment/pip check and git diff --check clean. No commit/push.
