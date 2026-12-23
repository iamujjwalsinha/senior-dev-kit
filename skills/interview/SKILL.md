---
name: interview
description: Conducts a focused technical discovery interview to resolve product, interface, and operational ambiguities before writing a spec or code. Use when a feature request is underspecified, spans multiple design tradeoffs, or lacks clear boundaries.
---

# Discovery Interview (`interview`)

Surface hidden requirements, constraints, and tradeoffs through short batches of high-leverage questions before locking a [`spec`](../spec/SKILL.md).

## Steps

1. **Read the codebase before asking**
   Inspect affected entry points, data models, auth patterns, and existing tests first. Never ask the user questions that `grep`, schema files, or `package.json` / `pyproject.toml` already answer.

2. **Map the decision gaps**
   Identify unresolved choices that materially change architecture or user-visible behavior: actors and permissions, input/output contracts, failure recovery, data migration impact, rollout constraints, and explicit non-goals.

3. **Ask at most 3–4 questions per turn**
   Group related questions into a short numbered list. For each question, present the concrete options you see in the codebase and recommend a default with a one-sentence tradeoff reason.

4. **Probe failure paths and boundaries**
   Once the happy path is clear, ask at least one targeted question about the sharpest edge case (concurrency, partial failure, backward compatibility, rate/size limits, or rollback).

5. **Know when to stop interviewing**
   Stop asking as soon as remaining choices are reversible implementation details. Summarize the agreed decisions and non-goals in a compact bullet list, confirm alignment, and hand off directly to [`spec`](../spec/SKILL.md).

## Pitfalls

- **Interrogating before reading:** Asking "What framework or database are you using?" when the repository is already open in front of you wastes trust and turns.
- **Twenty-question dumps:** Firing 12 open-ended questions in one message causes partial answers and missed constraints.
- **Open-ended bike-shedding:** Asking abstract preference questions without proposing a concrete default grounded in existing project conventions.
- **Endless discovery loops:** Continuing to interview over internal variable names or helper structure instead of transitioning to [`spec`](../spec/SKILL.md).
- **Coding mid-interview:** Editing production source files while core behavioral questions are still unanswered.

## Verification

- Every question asked could not have been answered directly by inspecting the repository.
- Confirm all high-impact dimensions are resolved: problem trigger, non-goals, external contract, permissions/trust boundary, and primary failure behavior.
- Present a written decision summary (`Agreed Decisions` + `Explicit Non-Goals`) and verify via `git status --short` that zero production files were modified during discovery.
