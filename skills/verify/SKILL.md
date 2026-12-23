---
name: verify
description: Runs full build, typecheck, lint, test, and working-tree checks to produce concrete evidence before claiming a task is complete. Use before marking any implementation, bugfix, or refactor done, and as the mandatory gate before ship.
---

# Verification Gate (`verify`)

Prove the current working tree actually builds, passes checks, and satisfies requirements using fresh command execution—never memory or visual inspection.

## Steps

1. **Discover the repository's real check commands**
   Inspect `package.json`, `Makefile`, `pyproject.toml`, `Cargo.toml`, `go.mod`, or `.github/workflows/` to find the exact commands CI runs for build, typechecking, linting, formatting, and tests. Do not invent flags or skip a configured check.

2. **Execute checks on the current working tree**
   Run each applicable check fresh *after* the final file edit (stale runs from three edits ago do not count):
   - Build / compile check
   - Static types check
   - Linter and formatter check
   - Automated test suite (targeted + affected/full suite)

3. **Run an end-to-end or smoke verification of the changed path**
   Exercise the real artifact where feasible (CLI invocation, API request against local server/test harness, migration up/down test, or reproducible script) to confirm wiring beyond unit tests.

4. **Inspect working-tree hygiene**
   Run `git status --short` and `git diff` to verify:
   - Zero stray debug logs, temporary files, or accidental `.env` / build artifacts staged or untracked
   - Zero skipped tests or lint/type suppressions sneaked in to mask failures
   - Every acceptance criterion in the active [`spec`](../spec/SKILL.md) or prompt has a matching proof item

5. **Emit a structured Verification Receipt**
   Report results in a compact receipt block listing:
   - `Command` | `Exit Code` | `Key Output` (pass counts, build artifact, errors=0)
   - `Acceptance Criteria Check:` criterion -> proving test/command
   - `Not Verified Locally:` exact items that could not run (missing credentials, external service, OS target) and why

## Pitfalls

- **Stale evidence:** Citing a green test run from before a "tiny last-minute cleanup" that broke an import.
- **Paraphrasing output:** Saying "all tests passed" without running the command in this turn or showing pass counts and exit codes.
- **Narrow-only testing:** Running a single unit test file while skipping the typechecker, linter, or neighboring integration tests that your signature change broke.
- **Hiding skipped checks:** Quietly omitting an integration suite that failed due to missing Docker/env instead of listing it under `Not Verified Locally`.

## Verification

- Every reported check ran after the latest file modification and returned exit code `0` (or any failure is explicitly surfaced as blocking, never declared "done").
- `git status --short` shows no untracked scratch debris or staged secrets.
- The final response includes the complete `Verification Receipt` with exact commands, exit codes, key outputs, and any `Not Verified Locally` disclosures.
