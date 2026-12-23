---
name: ship
description: Prepares a verified branch, validates commit and diff hygiene, and drafts or opens an evidence-backed pull request. Use when implementation is complete and verified and the developer wants to commit, push, or open a PR.
---

# Ship Pull Request (`ship`)

Package a verified change into clean commits and a pull request that carries its own proof, risk notes, and rollback plan.

## Steps

1. **Enforce pre-ship gates**
   Confirm these gates have run on the current tree before shipping:
   - [`scope-check`](../scope-check/SKILL.md): zero unapproved scope creep in the diff
   - [`code-review`](../code-review/SKILL.md): zero `Blocking` findings
   - [`security-check`](../security-check/SKILL.md): completed if auth, inputs, secrets, or dependencies changed
   - [`verify`](../verify/SKILL.md): fresh `Verification Receipt` with exit code `0` on all runnable checks

2. **Check branch and base alignment**
   Run `git status --short`, `git branch --show-current`, and `git log <base>..HEAD --oneline`. Confirm you are not committing directly to `main`/`master` unless explicitly instructed. Fetch/check against `<base>` for merge conflicts; if rebasing or merging `<base>` changes any file, re-run [`verify`](../verify/SKILL.md).

3. **Stage and commit cleanly**
   Stage specific files (`git add <paths>`, never blind `git add -A` when untracked files or `.env*` exist). Follow the repository's commit convention (`git log -n 10 --oneline`) with a subject explaining *what and why*, not "fix stuff" or "updates".

4. **Draft the evidence-backed PR body**
   Include four concise sections:
   - `## Summary` — problem solved and key design decisions (2–5 bullets)
   - `## Linked Context` — spec, plan, or ticket reference
   - `## Verification Evidence` — exact commands run, exit codes, and key output from [`verify`](../verify/SKILL.md) (plus `Not Verified Locally` if applicable)
   - `## Risks & Rollback` — migration/config/flag requirements and exact revert path

5. **Confirm before pushing or opening the PR**
   Confirm with the user before `git push -u origin <branch>` or `gh pr create` unless the user explicitly asked to push and open the PR in the prompt. Never run `git push --force` without explicit approval.

## Pitfalls

- **Shipping unverified rebases:** Resolving a merge conflict or applying a "quick polish commit" and pushing without re-running [`verify`](../verify/SKILL.md).
- **Blind `git add .`:** Sweeping local `.env`, scratch notes, editor swap files, or binaries into the commit.
- **Vague PR descriptions:** Opening a 15-file PR with "Implemented feature" and zero verification output, forcing human reviewers to guess how it was tested.
- **Unapproved remote side effects:** Pushing branches, force-pushing history, or tagging releases when the user only asked to prepare the commit locally.

## Verification

- `git status --short` is clean (or contains only user-owned untracked files intentionally left unstaged).
- `git diff <base>...HEAD --stat` matches the approved scope with zero stray files or secrets.
- The PR description (opened URL or saved/printed draft) contains `Summary`, `Verification Evidence` with real command outputs, and `Risks & Rollback`.
