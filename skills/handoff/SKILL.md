---
name: handoff
description: Writes a compact, high-signal session handoff artifact capturing exact repo state, verified progress, dead ends, and next steps. Use before ending a session, compacting context, switching agents/models, or pausing mid-feature.
---

# Session Handoff (`handoff`)

Preserve exact engineering state on disk so the next session or developer resumes in under two minutes without re-discovering context or repeating failed attempts.

## Steps

1. **Snapshot exact Git and workspace state**
   Run `git branch --show-current`, `git rev-parse --short HEAD`, `git status --short`, and `git diff --stat`. Record whether uncommitted edits exist and whether the working tree currently passes or fails tests.

2. **Record verified progress vs. remaining work**
   Reference the active [`spec`](../spec/SKILL.md) and [`plan`](../plan/SKILL.md) (if present). List completed tasks with the exact test/command that proved them, separate from partially completed or untouched tasks.

3. **Document dead ends and non-obvious constraints**
   Write down failed approaches already tried (with the concrete reason they failed) and subtle invariants discovered via [`debug`](../debug/SKILL.md) or [`git-archaeology`](../git-archaeology/SKILL.md) so the next session does not burn time repeating them.

4. **Specify the single immediate next action**
   End with one unambiguous first move for resumption: the exact file/line to open and the exact command to run first (for example, a currently failing test in a [`tdd`](../tdd/SKILL.md) cycle).

5. **Write the handoff document to disk**
   Save to `docs/handoffs/<YYYY-MM-DD>-<slug>.md` (or user-specified path) under ~80 lines using:
   - `## Snapshot` (branch, commit SHA, working-tree status, linked spec/plan)
   - `## Completed (Verified)`
   - `## In Progress & Remaining`
   - `## Dead Ends & Constraints` (do not repeat)
   - `## Next Command & Entry Point`

## Pitfalls

- **Transcript dumping:** Copying hundreds of lines of chat narrative instead of crisp facts, file paths, commit SHAs, and commands—bloating the next session's context window.
- **Claiming unverified items are done:** Listing half-wired code under `Completed` when tests have not run or are currently red.
- **Omitting failed experiments:** Leaving out a library limitation or schema constraint you spent 20 minutes hitting, guaranteeing the next agent tries the exact same broken approach.
- **Ambiguous resume pointer:** Ending with "continue implementing API" instead of naming the exact file, function, and test command to run first.

## Verification

- Run `ls -la <handoff-path>` to confirm the handoff artifact exists on disk and stays concise (under ~80 lines).
- Confirm the recorded branch name, commit SHA, and dirty-file list match live `git status --short` and `git rev-parse --short HEAD` output.
- Verify `Next Command & Entry Point` names a real file path in the workspace and an executable command.
