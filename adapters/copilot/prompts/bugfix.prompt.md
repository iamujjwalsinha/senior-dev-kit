---
description: "Stage-gated defect resolution workflow from historical triage and deterministic reproduction to a regression-tested, verified pull request."
agent: "agent"
---

<!-- Generated from workflows/bugfix.md by scripts/sync.py. Edit workflows/bugfix.md instead. -->

# Bugfix Workflow (`triage → reproduce → fix → verify → review → ship`)

Fix defects by proving the root cause before altering production code. Do not advance past a stage until its **Exit Gate** holds. Use [`handoff`](../../../skills/handoff/SKILL.md) if pausing mid-investigation.

---

## Stage 1: Triage & Context
- **Skill:** [`git-archaeology`](../../../skills/git-archaeology/SKILL.md) (optionally inside an isolated [`worktree`](../../../skills/worktree/SKILL.md))
- **Agent (optional):** [`debugger`](../../../agents/debugger.md)
- **Output Artifact:** Brief context note citing introducing/modifying commit SHAs, co-changing companion files, and historical invariants around the suspect area.
- **Exit Gate:** Existing constraints around the affected code path are documented so the fix will not delete load-bearing behavior; zero production edits made yet.

## Stage 2: Reproduce & Diagnose
- **Skill:** [`debug`](../../../skills/debug/SKILL.md)
- **Agent (optional):** [`debugger`](../../../agents/debugger.md)
- **Output Artifact:** Deterministic reproduction command/input and one-sentence root-cause statement citing exact `file:line` and failure mechanism.
- **Exit Gate:** Failure is reproduced reliably, root cause is confirmed by runtime/code evidence, and all failed trial edits or temporary debug logs are reverted.

## Stage 3: Fix via Failing Test
- **Skill:** [`tdd`](../../../skills/tdd/SKILL.md)
- **Output Artifact:** Automated regression test encoding the exact bug alongside the minimal root-cause production fix.
- **Exit Gate:** Regression test is observed failing before the fix (for the exact diagnosed cause) and passing after the minimal fix, with zero weakened existing assertions.

## Stage 4: Verify Regressions
- **Skill:** [`verify`](../../../skills/verify/SKILL.md)
- **Agent (optional):** [`qa`](../../../agents/qa.md)
- **Output Artifact:** Fresh `Verification Receipt` covering build, typecheck, lint, regression test, and full affected test suite.
- **Exit Gate:** All runnable checks executed after the final edit return exit code `0`, and `git diff` contains zero diagnostic print debris.

## Stage 5: Review & Scope Check
- **Skill:** [`scope-check`](../../../skills/scope-check/SKILL.md) → [`code-review`](../../../skills/code-review/SKILL.md) (plus [`security-check`](../../../skills/security-check/SKILL.md) if the bug touches auth, input validation, or dependencies)
- **Agent (optional):** [`reviewer`](../../../agents/reviewer.md) / [`security-auditor`](../../../agents/security-auditor.md)
- **Output Artifact:** Scope classification and review verdict confirming the fix cures the root cause without drive-by edits or collateral regressions.
- **Exit Gate:** Zero `Scope Creep` hunks, zero `Blocking` review/security findings, and [`verify`](../../../skills/verify/SKILL.md) re-run if any review adjustments occurred.

## Stage 6: Ship
- **Skill:** [`ship`](../../../skills/ship/SKILL.md)
- **Output Artifact:** Clean commit(s) and PR draft/URL containing root-cause summary, regression test proof, `Verification Evidence`, and blast-radius/rollback notes.
- **Exit Gate:** Clean working tree, user approval obtained before any remote push/PR creation, and PR body includes before/after test evidence.
