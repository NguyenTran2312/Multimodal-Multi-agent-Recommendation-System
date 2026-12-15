# Heldout30 execution implementation plan

> **For agentic workers:** Use superpowers:executing-plans to implement this approved protocol inline.

**Goal:** Freeze the user-approved 30 cases and labels, compare T/M/C, retain negative outcomes.

**Architecture:** A separate evaluation adapter scopes the existing index to 14 IDs before search. Original data is hashed and the index is copied into a temporary child-process workspace; C vectors exist only in memory. Labels are used only after retrieval.

**Tech Stack:** Independent .venv-local, cached pinned MiniLM/CLIP, Chroma, NumPy, pytest.

**Spec:** evaluation/heldout30/proposal_v1/PROTOCOL.md, explicitly approved with execution authorization by the user.

## Global Constraints

- Preserve all existing data and changes; no commit/push.
- Raw-query empty-preference ranking on 18 cases; complete metrics on 14 cases/7 clusters only.
- Production parser/policy robustness on 12 cases, extended equally to C by the user's request for all three methods.
- 14 identical candidate IDs; equal weights, depth14, output3; no tuning or paid agents.
- Three warm repeats, seeded interleaving20261214, paired cluster bootstrap10000 draws.
- Freeze checksum and implementation before first heldout retrieval; no mutation of the approved proposal.

## Review Focus

- Pre-search pool scope and strict filters survive all methods.
- C uses existing CLIP text descriptions, M stored photo vectors; no label-driven captions.
- U/null never become zero or enter complete means.
- Empty output due to unsupported restaurant/recipe routing is not counted as valid abstention.
- Freeze refuses overwriting/tampering, records original input hashes and query order.

## Task 1: Evaluation adapter and analysis

- [x] Add synthetic regression tests for scope, modality isolation, ties, metrics, U/null, cluster resampling and immutable freeze.
- [x] Observe failures; implement evaluation-only helpers and runner; rerun tests.
- [x] Review the adapter and protocol adherence before model execution.

## Task 2: Freeze and execute

- [x] Copy proposal byte-for-byte; record approval authority, inputs, models, code, configuration, environment and schedule hashes.
- [x] Run T/M/C on a temporary index copy, preserve timings and complete outputs.
- [x] Analyze primary metrics and robustness separately; write report and limitations.
- [x] Run full tests, verify all original hashes and git diff hygiene; no commit/push.
