---
name: tdd
description: Implements features and bug fixes through strict Red-Green-Refactor test-driven cycles. Use when adding new behavior, changing existing logic, or fixing a reproduced bug so every production code path is proven by a test observed failing first.
---

# Test-Driven Development (`tdd`)

Build software one observable behavior at a time by writing a failing test first, watching it fail for the expected reason, writing the smallest passing implementation, and refactoring only while green.

## Steps

1. **Isolate one atomic behavior**
   Select a single acceptance criterion or task from the approved [`spec`](../spec/SKILL.md) or [`plan`](../plan/SKILL.md) (or define one explicit behavior if working standalone). Identify the project's test runner command and the nearest existing test file before editing anything.

2. **Write one failing test (Red)**
   Add a focused test that exercises the target behavior through the module's public interface. Use real domain values and realistic boundary inputs. Mock only external boundaries you do not own or cannot run deterministically in-process (third-party HTTP APIs, system clock, external queues).

3. **Execute and verify the failure reason**
   Run the targeted test command immediately. Confirm the test fails because the behavior is missing or broken (assertion mismatch, missing symbol, unhandled branch) — not due to a syntax error, broken import, or misconfigured test environment.

4. **Write minimal passing code (Green)**
   Implement the smallest production code change that makes the new test pass without breaking existing tests. Do not add extra parameters, branches, configuration options, or helper classes for future cases that do not yet have a failing test.

5. **Re-run tests to prove Green**
   Execute the targeted test file and adjacent suite. Confirm exit code `0`. If an unexpected failure or regression surfaces and the cause is not immediately obvious from the diff, switch to [`debug`](../debug/SKILL.md) instead of guessing with trial-and-error edits.

6. **Refactor while Green, then repeat**
   Eliminate duplication, sharpen names, and tighten types across the touched code without altering observable behavior. Re-run the tests immediately after refactoring to prove they stay green, then return to Step 1 for the next behavior.

## Pitfalls

- **Tests after implementation:** Writing production code first yields tests wired around internal implementation details—or tautological tests that would still pass if the core requirement broke.
- **Mocking the subject under test:** Stubbing internal functions, data transformers, or local persistence when a real in-memory or test fixture is available proves mock configuration rather than production behavior.
- **Multi-behavior test monoliths:** Asserting five independent requirements inside a single test obscures which contract broke on failure and slows root-cause diagnosis.
- **Weakening tests to force Green:** Changing expected assertion values to match buggy output, deleting failing assertions, or adding `.skip` / `@ts-ignore` instead of fixing the production logic.
- **Refactoring during Red:** Restructuring neighboring code while tests are failing tangles structural edits with behavioral bugs and makes regressions expensive to unwind.

## Verification

- Every added or modified production behavior is backed by an automated test that was executed and observed failing before its implementation and passing immediately after.
- Run `git diff` to confirm zero skipped tests (`.skip`, `xit`, `pytest.mark.skip`, `#[ignore]`), zero disabled lint/type directives added as workarounds, and zero out-of-scope edits.
- Execute the affected test suite (and run full repository checks via [`verify`](../verify/SKILL.md) before marking the task complete) and report the exact test command, exit code `0`, and pass/fail summary.
