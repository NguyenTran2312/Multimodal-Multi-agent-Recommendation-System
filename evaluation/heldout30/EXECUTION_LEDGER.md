# Heldout30 execution ledger

Client date: 2026-12-15, Asia/Saigon. User approved protocol, all30cases, proposed labels and execution of all3methods. No commit/push.

- Preflight: proposal fingerprints and all proposal baseline inputs match. Captured292 existing files in `pre_run_baseline.json` before adding runner/tests/plan. HEAD a16c6794ba306538aab2a6d97fb1d082ebb6b4b6.
- Ruling: work in current checkout and preserve existing dirty changes — user explicitly requested local work without commits; moving work would risk excluding their changes.
- Ruling: keep proposal snapshots byte-identical, including historical draft flags — separate freeze authority records explicit user approval and overrides those flags without rewriting the approved artifact.
- Ruling: extend robustness T/M comparison to C with the identical policy — user explicitly requested all3methods; preserves fair parser/policy controls.
- Ruling: dish-only pool for robustness; record unsupported non-dish routing and never score it as successful abstention — the approved common universe has14dish representatives and no venue/recipe qrels. This is a bounded dish benchmark, not a full-app restaurant evaluation.
- Ruling: retain natural production routing rather than force dish intent — forcing correct intent would inject evaluator knowledge and conceal parser failures.
- Ruling: C uses exact float32 squared L2 on in-memory CLIP-text vectors with Chroma metadata filtering; T/M use the existing HNSW index — avoids creating any new index. Log numerical calibration and disclose backend latency differences.
- Ruling: log model-loading and control-corpus setup separately, then a first measured pass and3warm repeats. Shared models/corpus initialization mean first-pass timing is not independent cold-process or hardware-cold timing.
- Ruling: 10000paired cluster bootstrap draws with seed20261214; equally weight intent-group means. Complete groups all have2cases, so this agrees with case mean for the approved14case denominator.
- TDD: first synthetic test collection failed because benchmark module did not exist. Implemented helpers; one toy fixture initially omitted `documents`, corrected fixture. Initial9tests green, expanded to12including actual ephemeral Chroma filtering. No heldout texts were copied into tests.
- Verification before freeze: targeted12passed; full suite before final toy integration231passed/1dependency warning; environment preflight clean, pip check clean, git diff --check clean.
- Interface preflight: Chroma collection configuration contains a Python embedding-function object. Serialize its class and explicit unused status; do not alter the collection. No heldout query/model inference occurred during preflight.
- Review: one independent read-only runner/protocol review requested before freeze/model execution per requesting-code-review skill.
- Review result: no critical/important blockers;12synthetic tests independently passed. Minor naming issue addressed: determinism flag explicitly means identical ranking IDs and statuses, not identical floating-point component scores/preferences. Raw outputs retain all fields.

## Execution result

- Freeze manifest SHA-256: `d88e279920d1d76e4bc2fcd37be3365c27b1e9ca94f55477785b481af41ab81f`.
- First and only execution attempt: `run_v1`, exit 0, 360 retrieval calls, 36.14 seconds parent elapsed. Temporary index removed after child exit. All 292 original hashes match after execution.
- Official 14-case nDCG@3: T 0.6279694, M 0.6650862, C 0.6998820. M−T +0.0371168, cluster CI [-0.1508067,0.2271494]; planned gain threshold not met. M−C negative; no pixels-specific superiority claim.
- All 4 repetitions preserve candidate IDs and status. No model/weight/parser/data/label tuning or second evaluation run.
- Robustness: each method returns 9 U candidates on H19–21, 9 known-zero candidates on H23/H25/H26, and 6 unresolved/null candidates on H27/H29. H22/H24/H28/H30 route outside the scoped dish corpus and return empty; never counted as successful abstention/no-match.
- Ruling: raw outcome fallback names H27/H29 `FALSE_POSITIVE_RECOMMENDATIONS`, but null qrels do not establish candidate irrelevance. The report uses `MISSED_CLARIFICATION_WITH_UNRESOLVED_CANDIDATES` and records the naming clarification in `analysis_v1/robustness_interpretation.json`. Preserve raw results, frozen runner and labels unchanged; no rerun/rescore of official metrics.
- Report and all 30 case outcomes generated separately in `docs/review/HELDOUT30_TMC_RESULTS.md` and `analysis_v1`; editorial wording/spacing updated without changing any numbers. Derivative artifact hashes recorded separately from sealed raw run artifacts.
- Production code, approved proposal, original data/index and prior results remain unchanged. No commit/push.
- Post-freeze full-suite collection failed because pytest recursively collected the archived test snapshot and the real test under the same module name. Failure retained in `analysis_v1/pytest.log`. Inventory confirms all real tests are under `tests/`; append `testpaths = tests` to existing pytest.ini, preserving `pythonpath = .`. This changes collection configuration only, outside frozen runtime; no experiment rerun. Before-content/hash and fix rationale recorded in `analysis_v1/pytest_collection_fix.json`.
- Final full suite after collection fix: **232 passed, 1 dependency warning in 7.43s**; retained `analysis_v1/pytest_final.log`. `git diff --check` clean; `pip check` reports no broken requirements. Existing pytest.ini diff is exactly one added line. No commit/push.
