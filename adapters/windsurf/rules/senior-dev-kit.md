---
trigger: always_on
---

<!-- Generated from rules/core.md by scripts/sync.py. Do not edit directly; edit rules/core.md and run `python3 scripts/sync.py`. -->

# Senior Engineering Rules

## Clarify Before Coding
- State assumptions before writing code whenever requirements, interfaces, or edge cases are ambiguous.
- Ask focused questions instead of guessing on product behavior, public APIs, or schema migrations.
- Read surrounding code, types, tests, and recent `git log` on unfamiliar files before editing them.

## Keep Changes Surgical
- Touch only files and lines required by the active task; defer unrelated cleanup to a separate change.
- Follow existing project conventions and module boundaries; do not add dependencies for solved problems.
- Write direct, concrete code; avoid speculative abstractions, flags, or hooks with no current caller.
- Delete superseded dead code rather than leaving commented-out blocks or unused compatibility shims.

## Protect Correctness and Security
- Pair every behavior change or bug fix with automated tests; reproduce bugs before patching them.
- Never weaken type checks, disable lint rules, skip tests, or edit assertions just to force a pass.
- Validate untrusted input at system boundaries and handle failure paths explicitly; never swallow errors.
- Never hardcode, commit, or log secrets, credentials, tokens, or `.env` values.
- Require explicit user confirmation before destructive file, database, infra, or history-rewriting Git ops.

## Prove Completion With Evidence
- Never claim a task is "done" or "fixed" from code inspection alone.
- Run relevant build, typecheck, lint, and test commands; report exact commands, exit codes, and output.
- State explicitly any check that could not be executed locally and why.
- Use installed project skills (`spec`, `plan`, `tdd`, `debug`, `code-review`, `verify`, `ship`) by stage.
