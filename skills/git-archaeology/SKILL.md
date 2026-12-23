---
name: git-archaeology
description: Reconstructs why an unfamiliar or fragile file, function, or workaround exists using local Git history before modifying or deleting it. Use before refactoring legacy code, removing odd guards, or debugging regressions in unfamiliar modules.
---

# Git Archaeology (`git-archaeology`)

Recover the historical constraints and hidden invariants behind existing code from local Git commits before changing or deleting it.

## Steps

1. **Trace line-level and function-level evolution**
   Inspect how the target code arrived at its current form while ignoring whitespace/move noise:
   ```bash
   git log -L <start>,<end>:<file>
   git blame -w -C -C -L <start>,<end> -- <file>
   ```

2. **Find the introducing and modifying commits**
   For a specific identifier, error code, or magic constant, locate the exact commit that added or altered it:
   ```bash
   git log -S "<symbol-or-literal>" -p -- <path>
   git show --stat --patch <commit-sha>
   ```
   Read the full commit message, PR/issue references, and tests added alongside that commit.

3. **Check co-change companions and hotfix history**
   Identify files that consistently change together with `<file>` and check for prior reverts or bugfixes:
   ```bash
   git log -n 30 --name-only --pretty=format: -- <file> | sort | uniq -c | sort -nr | head -n 15
   git log --grep="revert\|fix\|regression" -i --oneline -n 20 -- <file>
   ```

4. **Extract active invariants vs. obsolete constraints**
   Separate constraints that still hold (external protocol quirk, race condition, data migration compatibility) from workarounds tied to deleted callers or upgraded dependencies. Verify whether those old callers or versions still exist in the repo today.

5. **Record findings before editing**
   Summarize the historical intent, cited commit SHAs, companion files to watch, and must-keep invariants so [`plan`](../plan/SKILL.md), [`debug`](../debug/SKILL.md), or [`tdd`](../tdd/SKILL.md) preserves them explicitly.

## Pitfalls

- **Chesterton's Fence deletion:** Ripping out an "unnecessary" retry, mutex, normalization step, or edge-case branch without checking the commit that added it—reintroducing a production incident fixed years ago.
- **Stopping at a formatting commit:** Reading `git blame` without `-w -C` and mistaking a repo-wide lint/reformat commit for the origin of the logic.
- **Missing silent companions:** Updating `<file>` while overlooking a serializer, fixture, or config file that co-changed with it in 80% of historical commits.
- **Treating old history as untouchable:** Preserving dead shims forever even after confirming via commit history and repo search that every legacy caller was removed.

## Verification

- Cite the exact commit SHA(s) and dates (`git show -s --format="%h %ad %s" <sha>`) that introduced or shaped the target code region.
- List co-changing companion files discovered from commit history and confirm whether the planned change affects them.
- State explicitly which historical invariants must remain protected by tests before any edit proceeds.
