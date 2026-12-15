# PF48 freeze and execution implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. One fresh read-only reviewer before model execution.

**Goal:** Execute the explicitly approved PF48 protocol on the post-fix source, preserving every existing file and all failures.

**Architecture:** A new evaluation-only adapter has two scopes: 14 representatives for raw ranking, all production collections for policy. T disables images; M uses stored photo vectors; C substitutes in-memory CLIP text vectors for dish images only. No source, data, old evaluation or approved proposal changes. Parent copies index; child exits before Windows cleanup.

**Tech Stack:** Existing .venv-local, NumPy, Chroma, cached MiniLM/CLIP, Pydantic/LangGraph, pytest. No new dependencies or network services.

**Spec:** evaluation/heldout48_postfix/proposal_v1/PROTOCOL.md and user approval/execution instruction.

## Global Constraints

- Proposal byte-identical; freeze approval manifest supersedes historical draft flags.
- Ranking 20 cases/10 groups, same14IDs, depth14/k3; policy28cases/full corpus/depth20/k3.
- 576 calls: 48 ×3methods ×(1firstpass+3warm), interleave seed20261215; 10000 paired cluster bootstrap draws.
- Gold labels enter analysis only after all retrieval outputs close. No oracle abstention, route/target filters or injected context.
- Preload/setup separate; firstpass is not process/hardware-cold latency.
- No heldout30 rerun, no source fixes/tuning from PF48 results; no commit/push.

## Review Focus

- Full policy corpus preserves real restaurant/recipe routing, ID types and availability.
- C uses16photo IDs in policy scope, excludes3text-only recipes from image channel; filters/ties align with M.
- Errors/empty routes remain failures, not correct abstention; guard-only outputs remain logged.
- Policy status/structural checks and content adjudication separated; controls' target recall distinct from false blocks.
- U/null/variant identity and denominators are never zero-filled or silently changed.

## Task 1: Harness and freeze

- [x] Add toy-only regression tests and observe failure.
- [x] Implement adapter, ranking summary, prepare/run scripts; verify tests.
- [x] Review implementation; freeze protocol/labels/config/source/env/model checksums before outputs.

## Task 2: Execute and report

- [x] Execute one immutable run; retain journal, representations, setup, errors and repeats.
- [x] Adjudicate policy content using frozen rubric, with same-author/non-independent limitation; report all48cases.
- [x] Verify existing-file hashes, test suite, old artifacts, data, source and HEAD; no commit/push.
