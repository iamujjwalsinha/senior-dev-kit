---
name: worktree
description: Creates, initializes, and cleans up isolated Git worktrees for parallel feature, bugfix, or refactor branches. Use when starting isolated branch work without stashing or disturbing uncommitted edits in the current working directory.
---

# Isolated Git Worktrees (`worktree`)

Run feature, bugfix, or risky refactor work in a dedicated directory tied to its own branch so parallel tasks never collide.

## Steps

1. **Inspect current repository and worktree state**
   Run `git status --short`, `git branch --show-current`, and `git worktree list`. Confirm the base ref (usually `origin/main` or `main`, refreshed via `git fetch origin` when network access is available).

2. **Choose a safe worktree path outside tracked directories**
   Place the worktree in a sibling directory (`../<repo>-wt-<slug>`) or an ignored `.worktrees/<slug>` directory—never inside a tracked folder without verifying `git check-ignore -q .worktrees`.

3. **Create the branch and worktree atomically**
   Run:
   ```bash
   git worktree add -b <type>/<slug> <worktree-path> <base-ref>
   ```
   (Use `git worktree add <worktree-path> <existing-branch>` if checking out an existing branch.)

4. **Bootstrap local dependencies and verify clean baseline**
   Inside `<worktree-path>`, install or link dependencies using the project's lockfile command (`npm ci`, `pnpm install --frozen-lockfile`, `uv sync`, `cargo check`, etc.). Copy only required local config templates (never commit secrets), and run the baseline test suite to confirm a green starting point before making changes.

5. **Clean up after merge or abandonment**
   Once the branch is merged via [`ship`](../ship/SKILL.md) or explicitly discarded by the user, check `git -C <worktree-path> status --short` to ensure no unsaved work remains, then run `git worktree remove <worktree-path>` and `git worktree prune`.

## Pitfalls

- **Nesting worktrees inside tracked paths:** Creating `.worktrees/` without `.gitignore` coverage causes the entire nested checkout to show up as untracked noise in the parent workspace.
- **Starting edits on a broken baseline:** Writing code in a fresh worktree before running baseline tests hides pre-existing environment or missing-dependency failures until the end.
- **Force-removing dirty worktrees:** Running `git worktree remove --force` without checking `git status` and confirming with the user destroys uncommitted work permanently.
- **Sharing mutable local SQLite/port state:** Running dev servers or local file databases simultaneously across two worktrees on colliding ports or shared paths.

## Verification

- Run `git worktree list` and confirm the new worktree path and target branch appear cleanly.
- If using an in-repo directory (`.worktrees/`), run `git check-ignore -v .worktrees` in the primary checkout and confirm exit code `0`.
- Run `git -C <worktree-path> status --short` (empty output) and run the project's baseline test/build check inside `<worktree-path>`, reporting command and exit code `0`.
