---
description: "End-to-end stage-gated workflow taking a feature from raw idea to an evidence-backed pull request (idea -> spec -> plan -> build -> test -> review -> ship)."
agent: "agent"
---

<!-- Generated from workflows/feature.md by scripts/sync.py. Edit workflows/feature.md instead. -->

# Feature Workflow (`idea → spec → plan → build → test → review → ship`)

Execute feature delivery through seven explicit gates. Do not advance past a stage until its **Exit Gate** is satisfied. If pausing mid-workflow, run [`handoff`](../../../skills/handoff/SKILL.md) to persist state on disk.

---

## Stage 1: Idea
- **Skill:** [`interview`](../../../skills/interview/SKILL.md) (paired with [`git-archaeology`](../../../skills/git-archaeology/SKILL.md) when extending legacy modules)
- **Agent (optional):** [`architect`](../../../agents/architect.md)
- **Output Artifact:** Written `Agreed Decisions` + `Explicit Non-Goals` summary in conversation or discovery notes.
- **Exit Gate:** Problem trigger, actors/permissions, primary failure behavior, and non-goals are confirmed with the user; `git status --short` shows zero production source edits.

## Stage 2: Spec
- **Skill:** [`spec`](../../../skills/spec/SKILL.md)
- **Agent (optional):** [`architect`](../../../agents/architect.md)
- **Output Artifact:** `docs/specs/<YYYY-MM-DD>-<slug>.md` containing `Problem`, `Non-Goals`, `Contracts and Data`, `Edge Cases and Failure Modes`, and falsifiable `Acceptance Criteria`.
- **Exit Gate:** Spec file exists on disk, every acceptance criterion is testable without vague adjectives, and the developer explicitly approves the spec.

## Stage 3: Plan
- **Skill:** [`plan`](../../../skills/plan/SKILL.md) (preceded by [`ticket-breakdown`](../../../skills/ticket-breakdown/SKILL.md) if >1 PR, and [`worktree`](../../../skills/worktree/SKILL.md) if isolating branch work)
- **Agent (optional):** [`architect`](../../../agents/architect.md)
- **Output Artifact:** `docs/plans/<YYYY-MM-DD>-<slug>.md` listing ordered atomic tasks (`Files`, `Change`, `Verify`, `Depends on`) and rollback notes.
- **Exit Gate:** Every referenced file path is verified against the repo, every task has an executable `Verify` command, baseline tests pass, and the developer approves the plan.

## Stage 4: Build
- **Skill:** [`tdd`](../../../skills/tdd/SKILL.md) (switching to [`debug`](../../../skills/debug/SKILL.md) if unexpected failures arise)
- **Output Artifact:** Incremental production code and automated tests covering every planned task and acceptance criterion.
- **Exit Gate:** Every new/changed behavior was preceded by a failing test observed red for the expected reason and turned green with minimal code; zero `.skip` or lint/type suppressions added.

## Stage 5: Test
- **Skill:** [`verify`](../../../skills/verify/SKILL.md)
- **Agent (optional):** [`qa`](../../../agents/qa.md)
- **Output Artifact:** Fresh `Verification Receipt` (exact build, typecheck, lint, test, and smoke commands, exit codes, pass counts, acceptance-criteria mapping, and `Not Verified Locally` disclosures).
- **Exit Gate:** All runnable checks ran after the final edit and exited `0`; `git status --short` shows no stray debug files or untracked debris.

## Stage 6: Review
- **Skill:** [`scope-check`](../../../skills/scope-check/SKILL.md) → [`code-review`](../../../skills/code-review/SKILL.md) → [`security-check`](../../../skills/security-check/SKILL.md) (mandatory whenever auth, untrusted input, secrets, or dependencies changed)
- **Agent (optional):** [`reviewer`](../../../agents/reviewer.md) and [`security-auditor`](../../../agents/security-auditor.md)
- **Output Artifact:** Scope disposition table + prioritized review/security findings with `Verdict`.
- **Exit Gate:** Zero unapproved `Scope Creep` hunks, zero `Blocking` code-review findings, zero `Critical`/`High` security findings, and [`verify`](../../../skills/verify/SKILL.md) re-run if any review fix modified files.

## Stage 7: Ship
- **Skill:** [`ship`](../../../skills/ship/SKILL.md)
- **Output Artifact:** Clean branch commit(s) and an opened or drafted PR containing `Summary`, `Linked Context`, pasted `Verification Evidence`, and `Risks & Rollback`.
- **Exit Gate:** Clean `git status --short`, diff matches approved scope, user confirmed remote push/PR action, and PR body carries reproducible verification output.
