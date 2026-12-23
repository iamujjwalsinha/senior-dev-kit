---
name: spec
description: Drafts a bounded, testable technical specification before planning or coding. Use when starting a new feature, changing a public interface or data model, or turning an ambiguous request into concrete acceptance criteria.
---

# Technical Specification (`spec`)

Turn a feature request or rough idea into an explicit, falsifiable contract on disk before creating an implementation plan or modifying production code.

## Steps

1. **Inspect existing context first**
   Read the user request alongside the affected modules, public types, routes, schemas, and tests in the repository. If more than two behavioral questions remain unresolved after reading the codebase, run [`interview`](../interview/SKILL.md) (if installed) or ask the user targeted questions before drafting the spec.

2. **State the problem and explicit non-goals**
   Write 2–4 sentences defining the exact problem, actor, and trigger. Immediately follow with a `Non-Goals` bullet list naming adjacent features, refactors, or optimizations intentionally excluded from this change.

3. **Define concrete interfaces and state changes**
   Specify exact inputs, outputs, types, CLI flags, API payloads, events, or schema migrations. Reference real file paths and existing symbol names from the repository rather than inventing placeholder abstractions.

4. **Enumerate edge cases and failure modes**
   List boundary conditions (empty, null, duplicate, oversized, concurrent, unauthorized, upstream timeout, partial write) and state the exact system behavior for each: status code, error type, rollback guarantee, or retry rule.

5. **Write falsifiable acceptance criteria**
   Express every requirement as an observable check (`Given / When / Then` or an explicit command/assertion pair) that maps directly to an automated test. Replace subjective adjectives ("fast", "clean", "graceful", "robust") with measurable thresholds or concrete behaviors.

6. **Write to disk and pause for approval**
   Save the document to `docs/specs/<YYYY-MM-DD>-<slug>.md` (or the repository's established specs directory) using this structure:
   - `## Problem`
   - `## Non-Goals`
   - `## Contracts and Data`
   - `## Edge Cases and Failure Modes`
   - `## Acceptance Criteria`
   - `## Open Decisions` (omit if none remain)

   Present the file path and a brief summary of key tradeoffs. Wait for explicit user approval before advancing to [`plan`](../plan/SKILL.md) or editing source files.

## Pitfalls

- **Implementation leakage:** Writing function-by-function edit instructions inside the spec instead of defining external behavior and boundaries. File-level task sequencing belongs in [`plan`](../plan/SKILL.md).
- **Unfalsifiable criteria:** Writing "handles errors gracefully" or "performs well" with no defined error shape, invariant, or latency/memory bound.
- **Silent scope expansion:** Sneaking unrelated cleanups, schema renames, or secondary features into the contract instead of isolating them under `Non-Goals`.
- **Codebase-blind design:** Proposing patterns, libraries, or error envelopes that conflict with how the repository already handles auth, validation, persistence, or logging.
- **Skipping the sign-off gate:** Treating a freshly written spec as permission to start changing production code in the same turn.

## Verification

- Run `ls -la <spec-path>` to confirm the specification exists on disk at the reported path.
- Confirm the file includes all five mandatory sections (`Problem`, `Non-Goals`, `Contracts and Data`, `Edge Cases and Failure Modes`, `Acceptance Criteria`) with zero placeholder markers.
- Audit every acceptance criterion: each bullet must describe an observable outcome testable via an automated assertion or CLI command.
- Run `git status --short` to verify that only the specification document was created or updated and no production source files were modified prematurely.
