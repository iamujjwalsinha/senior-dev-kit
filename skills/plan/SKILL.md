---
name: plan
description: Converts an approved specification or bounded change into an ordered, file-level implementation plan of atomic tasks. Use after spec sign-off and before writing production code on multi-file features, refactors, or migrations.
---

# Implementation Plan (`plan`)

Break an approved design into small, verifiable steps on disk so implementation proceeds without context drift or mid-build guesswork.

## Steps

1. **Validate prerequisites**
   Read the approved [`spec`](../spec/SKILL.md) (or confirm clear acceptance criteria exist for small changes). If the scope spans multiple independently deployable PRs, run [`ticket-breakdown`](../ticket-breakdown/SKILL.md) first and plan one ticket at a time.

2. **Trace exact touch points**
   Locate every file to create, modify, or delete. If unfamiliar legacy files are involved, run [`git-archaeology`](../git-archaeology/SKILL.md) first so hidden invariants are accounted for before ordering edits.

3. **Sequence into atomic, testable tasks**
   Order tasks so the repository compiles and passes tests at every checkpoint:
   - Schema/types and boundary contracts first
   - Core domain logic paired with tests via [`tdd`](../tdd/SKILL.md)
   - Wiring (routes, CLI flags, UI, config) and integration tests
   - Cleanup of superseded code paths last

4. **Define each task completely**
   For every task, record four fields:
   - `Files:` exact relative paths touched
   - `Change:` specific behavior or contract added/modified (2–4 lines, no full code dumps)
   - `Verify:` exact test or typecheck command proving the task succeeded
   - `Depends on:` task number(s), if any

5. **Identify rollout and rollback risks**
   Note backwards-compatibility hazards (migrations, env vars, feature flags, cache keys) and how the change can be reverted safely without data loss.

6. **Save and gate for execution**
   Write the plan to `docs/plans/<YYYY-MM-DD>-<slug>.md` (or the repo's plan folder). Present task count and risk notes, and pause for approval before starting [`tdd`](../tdd/SKILL.md).

## Pitfalls

- **Giant coupled steps:** Writing a single task that edits 12 files across database, API, and UI with no intermediate test command.
- **Vague file targets:** Writing "update relevant services" instead of listing exact relative paths verified in the workspace.
- **Testing saved for the end:** Deferring all tests to a final "Write unit tests" task instead of embedding verification into every behavioral task.
- **Writing the code inside the plan:** Pasting 300 lines of untested implementation prose into Markdown instead of concise behavioral contracts and commands.

## Verification

- Run `ls -la <plan-path>` to confirm the plan file is saved on disk.
- Verify every path listed under `Files:` either exists in the repo (`ls`) or is explicitly marked `(new)`.
- Confirm every task specifies an executable `Verify:` command and no task touches unrelated modules outside the spec.
- Run `git status --short` to confirm no production source edits occurred during planning.
