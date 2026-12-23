# Contributing to `senior-dev-kit`

`senior-dev-kit` favors a small set of high-signal files over broad catalog sprawl. Every line added to this repository costs context tokens across real engineering sessions and must earn its place.

---

## Design & Writing Standards

1. **Every line must change agent behavior.** Cut generic advice ("write clean, maintainable code") in favor of concrete, observable directives ("reproduce bugs with a failing test before patching").
2. **One home for each idea.** Never duplicate TDD steps inside `rules/core.md` or copy verification rules into `ship/SKILL.md`. Put each procedure in one canonical file and link to it.
3. **Respect hard size budgets:**
   - [`rules/core.md`](./rules/core.md) and every derived always-loaded rule file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, Cursor `.mdc`, Windsurf rules, Copilot instructions): **strictly under 60 lines** (enforced by [`scripts/sync.py`](./scripts/sync.py)).
   - Every `skills/<name>/SKILL.md`: **strictly under 150 lines**, containing YAML frontmatter (`name` matching folder name, third-person `description` stating what and when) followed by `## Steps`, `## Pitfalls`, and `## Verification`.
4. **Standalone + full-kit composability.** Users may adopt the full repository or install a single skill (`npx skills add ... --skill <name>`). Link to sibling skills (`../verify/SKILL.md`), and make sure instructions remain coherent if a sibling skill is absent.
5. **Originality and licensing.** Write every file from scratch. Do not copy or paraphrase prose, scripts, or branding from other repositories. See [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md).
6. **Complete files only.** Do not submit unfinished stub markers, deferred placeholders, or invented benchmark numbers.

---

## Canonical vs. Derived Files

Never hand-edit generated files. Edit the canonical source and regenerate adapters:

| Canonical Source | Generated Outputs (via `python3 scripts/sync.py`) |
| :--- | :--- |
| [`rules/core.md`](./rules/core.md) | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `adapters/cursor/rules/senior-dev-kit.mdc`, `adapters/cursor/.cursorrules`, `adapters/windsurf/rules/senior-dev-kit.md`, `adapters/windsurf/.windsurfrules`, `adapters/copilot/copilot-instructions.md` |
| `agents/*.md` | `adapters/claude/agents/*.md`, `adapters/cursor/agents/*.md`, `adapters/gemini/agents/*.md`, `adapters/copilot/agents/*.agent.md`, `adapters/codex/agents/*.toml` |
| `workflows/*.md` | `adapters/windsurf/workflows/*.md`, `adapters/copilot/prompts/*.prompt.md` |

After editing any canonical file, run:

```bash
python3 scripts/sync.py
```

---

## Required Checks Before Opening a Pull Request

Run all three verification commands from the repository root and paste their output into your pull request description:

```bash
python3 scripts/sync.py --check
python3 scripts/check-links.py
python3 hooks/test_guard.py
```

All three commands must exit with status `0`.

If you add or modify a pattern in [`hooks/destructive-command-guard.py`](./hooks/destructive-command-guard.py):
- Add both a **blocked** test case and a **safe near-miss allowed** test case to [`hooks/test_guard.py`](./hooks/test_guard.py).
- Update [`hooks/README.md`](./hooks/README.md) if the scope of what is caught—or not caught—changes.
