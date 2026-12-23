---
name: code-review
description: Performs a defect-first engineering review of a Git diff against its specification, invariants, and test coverage. Use before opening or merging a pull request, or when asked to review local changes or a branch diff.
---

# Code Review (`code-review`)

Audit a change with fresh skepticism to catch real defects, missing failure handling, and weak tests before code reaches reviewers or production.

## Steps

1. **Establish intent and diff surface**
   Read the active [`spec`](../spec/SKILL.md), ticket, or user request, then inspect the full diff (`git diff <base>...HEAD` and unstaged `git diff`). Run [`scope-check`](../scope-check/SKILL.md) if the diff touches files outside the stated goal, and pair with [`security-check`](../security-check/SKILL.md) whenever auth, untrusted input, secrets, or dependencies changed.

2. **Read surrounding callers, not just diff hunks**
   Open modified files around each hunk to check callers, shared state, transaction boundaries, and type contracts that `git diff`'s 3-line context window hides.

3. **Audit correctness and failure modes**
   Check specifically for:
   - Broken invariants, off-by-one boundaries, null/empty/duplicate inputs
   - Race conditions, missing idempotency, leaked resources, or partial-write corruption
   - Swallowed errors, misleading status codes, or breaking API/schema changes
   - Hidden coupling or dead code left behind after refactoring

4. **Audit test proof**
   Verify tests fail if the new logic is broken, cover primary edge/error cases, and avoid tautological mocks or weakened assertions.

5. **Report prioritized, evidence-backed findings**
   Group findings into `Blocking` (must fix before merge: bugs, data loss, broken contracts, missing critical tests), `Important` (should fix: fragile edge handling, maintainability traps), and `Nit` (optional clarity polish; cap at 3). For every finding, cite `file:line`, explain the concrete failure scenario, and state the minimal fix. End with `Verdict: Approve | Request Changes`.

## Pitfalls

- **Style-only bike-shedding:** Filing 10 naming nits while missing a race condition, silent error catch, or broken backward compatibility.
- **Diff-tunnel vision:** Approving a signature or return-value change without grep-checking callers outside the modified files.
- **Hypothetical nit inflation:** Flagging speculative scale problems ("what if 10M rows") that violate declared `Non-Goals` while ignoring real bugs.
- **Rubber-stamping self-written code:** Declaring "LGTM" without re-reading every changed hunk against the spec's acceptance criteria.

## Verification

- Confirm every changed file in `git diff --name-only <base>...HEAD` (or working tree diff) was inspected alongside its callers and corresponding tests.
- Every reported finding includes an exact `file:line` reference, a concrete failure/maintenance impact, and a clear remediation.
- If `Verdict: Approve` is issued, confirm zero `Blocking` findings remain and [`verify`](../verify/SKILL.md) evidence exists for the current tree.
