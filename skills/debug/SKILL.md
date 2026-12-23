---
name: debug
description: Diagnoses bugs, test failures, and regressions through systematic reproduction and root-cause isolation before patching. Use whenever a test fails unexpectedly, a bug report arrives, or a build/runtime error has an unclear cause.
---

# Root-Cause Debugging (`debug`)

Find and prove the actual cause of a defect before changing production logic. Never stack speculative fixes.

## Steps

1. **Reproduce deterministically**
   Capture the exact error message, stack trace, input, and environment. Execute a command or minimal test that triggers the failure reliably. If it is intermittent, narrow timing, concurrency, ordering, or shared-state inputs until you can trigger or observe it cleanly.

2. **Localize the fault boundary**
   Trace data flow backward from the failing line to the first point where actual state diverges from expected state. Check recent changes (`git log -n 10 --oneline`, `git diff`) and run [`git-archaeology`](../git-archaeology/SKILL.md) on unfamiliar legacy code before assuming existing logic is wrong.

3. **Form one falsifiable hypothesis at a time**
   Write down the single most likely root cause and one minimal experiment (a targeted log, assertion, or debugger check) that will either confirm or refute it. Run the experiment.

4. **Revert failed experiments immediately**
   If an experiment disproves the hypothesis, revert any temporary edits or failed trial fixes (`git checkout -- <file>`) before testing the next hypothesis. After three failed hypotheses, pause, summarize the evidence gathered, and check architectural assumptions with the user.

5. **Convert the root cause into a failing test, then fix**
   Once the root cause is proven, remove all temporary debug logging and switch to [`tdd`](../tdd/SKILL.md): encode the bug as a clean automated regression test, confirm it fails for that exact cause, apply the minimal root-cause fix (not a symptom guard at the crash site), and verify green.

## Pitfalls

- **Shotgun patching:** Mutating three files at once "to see if it helps," leaving inert defensive checks behind when only the third edit mattered.
- **Masking symptoms:** Adding a `?.` / `if (!x) return` null guard at the crash site instead of discovering why an invariant-violating `null` entered the pipeline.
- **Mutating the test to match the bug:** Updating expected test output without proving from the [`spec`](../spec/SKILL.md) or git history that the old expectation was wrong.
- **Leaving diagnostic debris:** Committing `console.log`, `print`, temporary timeouts, or commented-out blocks after finding the fix.

## Verification

- State the root cause in one clear sentence citing the exact `file:line` and mechanism that produced the failure.
- Show command output of the regression test failing before the fix (or when the fix is stashed) and passing with the fix applied.
- Run `git diff` to confirm all temporary diagnostic prints and failed trial edits are removed.
- Run [`verify`](../verify/SKILL.md) across the affected suite to confirm zero collateral regressions.
