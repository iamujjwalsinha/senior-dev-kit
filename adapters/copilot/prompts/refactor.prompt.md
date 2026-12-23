---
description: "Behavior-preserving structural refactoring workflow protected by Git archaeology, baseline characterization tests, green-to-green atomic steps, and scope enforcement."
agent: "agent"
---

<!-- Generated from workflows/refactor.md by scripts/sync.py. Edit workflows/refactor.md instead. -->

# Refactor Workflow (`archaeology → baseline → plan → transform → verify → ship`)

Restructure code without changing external observable behavior. Every stage must clear its **Exit Gate** before proceeding. Use [`handoff`](../../../skills/handoff/SKILL.md) if pausing between steps.

---

## Stage 1: Archaeology & Boundary Contract
- **Skill:** [`git-archaeology`](../../../skills/git-archaeology/SKILL.md) → [`spec`](../../../skills/spec/SKILL.md)
- **Agent (optional):** [`architect`](../../../agents/architect.md)
- **Output Artifact:** `docs/specs/<YYYY-MM-DD>-refactor-<slug>.md` recording historical invariants to preserve, exact target structural state, and explicit `Non-Goals` (zero external behavior changes).
- **Exit Gate:** Historical commit reasons and companion files are accounted for, external contracts that must remain identical are listed, and the developer approves the boundary spec.

## Stage 2: Baseline Lock
- **Skill:** [`verify`](../../../skills/verify/SKILL.md) (plus [`tdd`](../../../skills/tdd/SKILL.md) to add characterization tests if existing coverage has blind spots; isolate in [`worktree`](../../../skills/worktree/SKILL.md) for wide refactors)
- **Agent (optional):** [`qa`](../../../agents/qa.md)
- **Output Artifact:** Green baseline `Verification Receipt` plus any characterization tests locking current inputs, outputs, and edge behaviors prior to structural edits.
- **Exit Gate:** All existing and newly added characterization tests pass (`exit 0`) against the *unmodified* production implementation.

## Stage 3: Atomic Plan
- **Skill:** [`plan`](../../../skills/plan/SKILL.md) (preceded by [`ticket-breakdown`](../../../skills/ticket-breakdown/SKILL.md) if the refactor exceeds ~400 diff lines)
- **Agent (optional):** [`architect`](../../../agents/architect.md)
- **Output Artifact:** `docs/plans/<YYYY-MM-DD>-refactor-<slug>.md` sequencing small mechanical moves (extract, inline, rename, rewire callers, delete dead shim) where every checkpoint compiles and passes tests.
- **Exit Gate:** Plan contains zero mixed behavior+structure tasks, every step names exact files and `Verify` commands, and the developer approves the sequence.

## Stage 4: Incremental Transform
- **Skill:** [`tdd`](../../../skills/tdd/SKILL.md) (green-to-green refactoring loop; invoke [`debug`](../../../skills/debug/SKILL.md) or revert step immediately if any test turns red)
- **Output Artifact:** Clean structural commits/changes with superseded dead code and unused compatibility shims removed.
- **Exit Gate:** Tests run and stay green after *each* atomic plan task, existing public assertion contracts remain untouched, and no dead code is left behind.

## Stage 5: Full Verification
- **Skill:** [`verify`](../../../skills/verify/SKILL.md)
- **Agent (optional):** [`qa`](../../../agents/qa.md)
- **Output Artifact:** Post-refactor `Verification Receipt` confirming build, typecheck, lint, characterization tests, and full test suite pass cleanly.
- **Exit Gate:** Fresh exit code `0` across all runnable checks after the final cleanup edit, with zero new type/lint suppressions.

## Stage 6: Review & Ship
- **Skill:** [`scope-check`](../../../skills/scope-check/SKILL.md) → [`code-review`](../../../skills/code-review/SKILL.md) → [`ship`](../../../skills/ship/SKILL.md)
- **Agent (optional):** [`reviewer`](../../../agents/reviewer.md)
- **Output Artifact:** Scope audit confirming zero accidental behavior changes, review approval, and PR carrying baseline-vs-final `Verification Evidence`.
- **Exit Gate:** Zero behavioral drift, zero `Blocking` findings, clean working tree, and user-approved PR/commit ready for review.
