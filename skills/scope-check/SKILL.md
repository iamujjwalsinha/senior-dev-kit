---
name: scope-check
description: Audits a Git diff against the stated ticket, spec, or user prompt to detect scope creep and unrelated edits. Use before code review or shipping, or whenever an implementation session touched more files than planned.
---

# Scope Check (`scope-check`)

Compare every changed file and hunk against the stated goal so pull requests stay small, reviewable, and free of unrequested side quests.

## Steps

1. **Pin the authoritative scope contract**
   Read the active [`spec`](../spec/SKILL.md), [`plan`](../plan/SKILL.md), ticket, or original user request. Extract the exact deliverables and any declared `Non-Goals`.

2. **Inventory the full diff**
   Run `git status --short`, `git diff --stat <base>...HEAD`, and `git diff --stat` (for uncommitted edits). Inspect every changed hunk (`git diff <base>...HEAD` and `git diff`).

3. **Classify every changed hunk**
   Assign each file/hunk to one of three buckets:
   - `In-Scope:` Directly implements or tests a requested deliverable.
   - `Required Supporting:` Mechanical update strictly forced by the change (for example, updating a call site after an approved signature change, or lockfile diff for an approved dependency).
   - `Scope Creep:` Unrequested refactors, formatting sweeps on untouched lines, extra config knobs, speculative helpers, or secondary features.

4. **Decide disposition per creep item**
   For every `Scope Creep` item, recommend one concrete action:
   - `Revert:` Undo drive-by formatting, unused helpers, or speculative abstractions.
   - `Split:` Move valuable but independent cleanup/bugfixes into a separate branch or follow-up ticket.
   - `Justify:` Keep *only* if reverting breaks compilation/tests, and reclassify as `Required Supporting` with explicit proof.

5. **Execute approved trims and re-verify**
   After confirming disposition (or reverting obvious drive-by noise you introduced in the current session), re-run [`verify`](../verify/SKILL.md) to ensure the trimmed tree still builds and passes tests cleanly.

## Pitfalls

- **Rationalizing drive-by edits:** Labeling unrelated renames or file-wide formatter diffs as "Required Supporting" just because the file was already open.
- **Checking `--stat` only:** Missing an unrequested behavior change or debug flag hidden inside an otherwise in-scope file because individual hunks were not read.
- **Silently deleting user edits:** Reverting pre-existing uncommitted changes authored by the developer without asking first.
- **Skipping tests after trimming:** Assuming removing "extra" code cannot break imports or tests without re-running [`verify`](../verify/SKILL.md).

## Verification

- Produce a complete file/hunk table covering 100% of `git status --short` and `git diff --name-only <base>...HEAD` entries with bucket (`In-Scope`, `Required Supporting`, `Scope Creep`) and action (`Keep`, `Split`, `Revert`).
- Confirm zero unapproved `Scope Creep` items remain in the diff before advancing to [`code-review`](../code-review/SKILL.md) or [`ship`](../ship/SKILL.md).
