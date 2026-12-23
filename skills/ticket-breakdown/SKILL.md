---
name: ticket-breakdown
description: Decomposes a specification or multi-PR initiative into small, vertical, independently reviewable tickets. Use when a feature is too large for a single pull request or needs parallelizable milestones with explicit dependency ordering.
---

# Ticket Breakdown (`ticket-breakdown`)

Slice an approved [`spec`](../spec/SKILL.md) into vertical, end-to-end increments where every ticket leaves `main` green and reviewable under ~400 changed lines.

## Steps

1. **Establish the seam boundaries**
   Read the approved [`spec`](../spec/SKILL.md) and inspect the codebase's deployment boundaries (migrations, internal modules, API endpoints, UI entry points, feature flags).

2. **Slice vertically, not horizontally**
   Carve each ticket so it delivers one narrow, testable slice end-to-end (for example: additive schema + read/write path for one case + test), rather than horizontal layers ("all DB tables", "all endpoints", "all tests"). Allow a standalone foundation ticket only for non-breaking schema or interface groundwork that unblocks parallel slices.

3. **Write self-contained ticket specs**
   For each ticket, include:
   - `Title` and one-sentence user/system outcome
   - `In Scope` and `Out of Scope` bullets
   - `Blocked By` (explicit ticket IDs; minimize linear chains)
   - `Affected Areas` (concrete directories/modules)
   - `Acceptance Check` (exact observable behavior or command proving completion)

4. **Verify safe merge order**
   Check that merging Ticket `N` without Ticket `N+1` will not break builds, expose half-wired UI/routes to users, or lock tables destructively. Gate incomplete user-facing flows behind an existing flag mechanism or keep wiring in the final slice.

5. **Save and confirm sequence**
   Write the breakdown to `docs/tickets/<YYYY-MM-DD>-<slug>.md` (or output in the user's tracker format when requested). Present the dependency graph and confirm which ticket to take into [`plan`](../plan/SKILL.md) first.

## Pitfalls

- **Horizontal layer cakes:** Creating separate tickets for "models", "controllers", "frontend", and "tests" so nothing works end-to-end until the final PR merges.
- **Unmergeable intermediate states:** Designing Ticket 1 with breaking signature changes that break callers left for Ticket 2.
- **Hidden circular dependencies:** Writing tickets that sound independent in prose but edit the exact same hot file lines concurrently.
- **Dedicated "add tests later" tickets:** Splitting automated tests out of the ticket that introduces the production behavior.

## Verification

- Confirm every ticket in the breakdown has explicit `In Scope`, `Out of Scope`, `Blocked By`, and an executable `Acceptance Check`.
- Trace the dependency graph from Ticket 1 to Ticket N to confirm zero cycles and confirm `main` remains deployable after each individual ticket merges.
- Check total coverage against the source [`spec`](../spec/SKILL.md): every acceptance criterion in the spec maps to at least one ticket, with zero extra unrequested tickets.
