# Robustness dev fixes implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline; one final read-only review.

**Goal:** Fix missing-evidence and clarification failures using new dev regressions while preserving frozen heldout artifacts and all original data.

**Architecture:** Keep existing deterministic parser, retrieval and graph. Add explicit evidence requirements to strict preferences and a shared policy module: unresolved context asks a targeted question before retrieval/agents; hard evidence requirements admit only same-record, sourced, verified facts. Unknowns stop recommendations with a distinct explanation. Broaden exact-only target extraction without food-name allowlists. Preserve existing image-confirmation behavior and soft preferences.

**Tech Stack:** Existing Python/Pydantic/LangGraph/pytest in .venv-local; no new dependency, download, index rebuild or paid calls.

**Spec:** User authorizes fixing the failure classes described in docs/review/HELDOUT30_TMC_RESULTS.md, with dev tests; frozen benchmark must remain unchanged and must not be rerun as a fresh heldout.

## Global Constraints

- Keep evaluation/heldout30 (proposal, frozen, runner, results and analysis), existing evaluation/dev10 and data byte-identical.
- New paraphrases/numbers/targets and synthetic evidence records go in evaluation/dev_robustness/v1 and tests; no heldout query strings/IDs in production or tests.
- Old heldout results remain historical for the original source; changing source intentionally invalidates original runtime checksum verification. No new heldout scores.
- Preserve current dirty checkout and existing fixes; no commit/push.
- Schema additions default to None to preserve old strict-constraint behavior.

## Review Focus

- Missing context blocked before free/paid extraction, retrieval and web, in plain and compiled workflows.
- Positive sourced evidence can pass; unknown, false, conflicting units or another record's evidence cannot pass.
- Soft preferences/negation/alternatives do not silently become hard constraints.
- New evidence gate runs before truncation/dedup and applies equally to merged web/local results.
- Image present, standalone queries and recipe/restaurant intent keep working.

## Task 1: Reproduce and implement policy

- [x] Add independent dev cases and regression tests; observe failures.
- [x] Add schema/parser/context/evidence gates and workflow/UI propagation.
- [x] Run targeted and full suites; fix regressions with tests.

## Task 2: Verify and document

- [x] One read-only reviewer checks final implementation and protocol isolation.
- [x] Record dev outcomes, limits and checksum verification; protect frozen/data artifacts.
- [x] Report tests and preserved changes; no commit/push.
