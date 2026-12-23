# senior-dev-kit

**Take a feature from rough idea to a verified, reviewable pull request—without turning your AI coding agent into a black box.**

`senior-dev-kit` is a compact, open-source set of SDLC skills, standing rules, specialist agent configs, stage-gated workflows, and a pre-execution destructive-command guard for **Claude Code**, **Cursor**, **OpenAI Codex**, **Gemini CLI**, **Windsurf**, and **GitHub Copilot**.

Adopt the full kit across a repository or install a single skill in 10 seconds.

---

## Why This Exists

Out of the box, coding agents jump straight from a vague prompt into multi-file edits, bundle unrequested refactors, weaken failing tests to force a green run, and declare "done!" without running the build.

Heavyweight meta-frameworks swing to the opposite extreme: thousands of lines of always-loaded prompts that eat your context window and take away developer control.

`senior-dev-kit` takes a deliberately small, modular middle path:
- **Tiny always-on footprint:** The canonical rules file ([`rules/core.md`](./rules/core.md)) is **25 lines** (every derived tool file stays under 35 lines).
- **On-demand skills (< 150 lines each):** 14 single-purpose `SKILL.md` playbooks (38–51 lines each) following the open [Agent Skills specification](https://agentskills.io/specification). Your agent loads ~50 tokens of frontmatter at startup and reads a skill body only when the stage matches.
- **Zero-drift multi-tool adapters:** One canonical source generates `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, Cursor `.mdc`, Windsurf rules/workflows, Copilot instructions/agents/prompts, and Codex `.toml` subagents via [`scripts/sync.py`](./scripts/sync.py).
- **Deterministic guardrails where prompts aren't enough:** A tested Python 3 pre-command hook ([`hooks/destructive-command-guard.py`](./hooks/destructive-command-guard.py)) blocks catastrophic shell, Git, database, and infrastructure commands across all 6 tools before execution.
- **Evidence over self-certification:** Every skill, agent, and workflow defines "done" as pasted commands, exit codes, and output—plus explicit disclosure of anything not verified locally.

---

## What's Inside

### 1. Always-Loaded Rules ([`rules/core.md`](./rules/core.md))
Four behavioral invariants enforced on every turn: **Clarify Before Coding**, **Keep Changes Surgical**, **Protect Correctness and Security**, and **Prove Completion With Evidence**. Derived into [`AGENTS.md`](./AGENTS.md), [`CLAUDE.md`](./CLAUDE.md), [`GEMINI.md`](./GEMINI.md), and tool-specific rule files under `adapters/`.

### 2. Composable SDLC Skills (`skills/<name>/SKILL.md`)

| Stage | Skill | When It Triggers |
| :--- | :--- | :--- |
| **Discover** | [`interview`](./skills/interview/SKILL.md) | Request has unresolved product, contract, or failure-mode tradeoffs |
| **Discover** | [`git-archaeology`](./skills/git-archaeology/SKILL.md) | Touching unfamiliar legacy code, odd workarounds, or fragile modules |
| **Define** | [`spec`](./skills/spec/SKILL.md) | Drafting problem, `Non-Goals`, contracts, failure modes, and falsifiable acceptance criteria |
| **Plan** | [`ticket-breakdown`](./skills/ticket-breakdown/SKILL.md) | Slicing a multi-PR epic into vertical, independently mergeable increments |
| **Plan** | [`plan`](./skills/plan/SKILL.md) | Sequencing an approved spec into atomic file-level tasks with `Verify` commands |
| **Isolate** | [`worktree`](./skills/worktree/SKILL.md) | Spinning up an isolated Git worktree and baseline-testing before edits |
| **Build** | [`tdd`](./skills/tdd/SKILL.md) | Implementing features or fixes via strict Red-Green-Refactor cycles |
| **Diagnose** | [`debug`](./skills/debug/SKILL.md) | Reproducing failures and isolating root causes one hypothesis at a time |
| **Verify** | [`verify`](./skills/verify/SKILL.md) | Running fresh build, typecheck, lint, test, and smoke checks to emit a `Verification Receipt` |
| **Audit** | [`scope-check`](./skills/scope-check/SKILL.md) | Auditing `git diff` hunks against the spec/ticket to revert or split scope creep |
| **Audit** | [`code-review`](./skills/code-review/SKILL.md) | Defect-first diff review checking callers, invariants, error handling, and test quality |
| **Audit** | [`security-check`](./skills/security-check/SKILL.md) | Source-to-sink review of AuthN/AuthZ, input validation, secrets, and dependency diffs |
| **Deliver** | [`ship`](./skills/ship/SKILL.md) | Enforcing pre-ship gates, clean commits, and an evidence-carrying PR description |
| **Pause** | [`handoff`](./skills/handoff/SKILL.md) | Capturing branch/SHA state, verified progress, dead ends, and next command before stopping |

### 3. Specialist Agents (`agents/`)
Five scoped roles with explicit `Scope`, `Inputs`, `Outputs`, and `Must Not Do` boundaries:
[`architect`](./agents/architect.md) (read-only), [`reviewer`](./agents/reviewer.md) (read-only), [`debugger`](./agents/debugger.md), [`qa`](./agents/qa.md), and [`security-auditor`](./agents/security-auditor.md) (read-only).

### 4. Stage-Gated Workflows (`workflows/`)
End-to-end playbooks naming the exact **Skill**, **Output Artifact**, and **Exit Gate** at every step:
- [`feature`](./workflows/feature.md): `Idea → Spec → Plan → Build → Test → Review → Ship`
- [`bugfix`](./workflows/bugfix.md): `Triage & Context → Reproduce & Diagnose → Fix via Failing Test → Verify Regressions → Review & Scope Check → Ship`
- [`refactor`](./workflows/refactor.md): `Archaeology & Boundary Contract → Baseline Lock → Atomic Plan → Incremental Transform → Full Verification → Review & Ship`

### 5. Destructive-Command Guard ([`hooks/`](./hooks/README.md))
Zero-dependency Python 3 pre-execution hook blocking catastrophic `rm -rf`, `git reset --hard`, `git clean -f`, force-pushes, `--no-verify` bypasses, `DROP`/`TRUNCATE`/unbounded `DELETE`, `terraform destroy`, and `curl | bash` pipelines—with an automated test suite ([`hooks/test_guard.py`](./hooks/test_guard.py)) and an honest threat-model breakdown of what static command hooks cannot catch.

---

## Tool Compatibility Matrix

Checked against official documentation for each tool (including legacy rule formats and Gemini CLI `v0.26+` extensibility):

| Capability | Claude Code | Cursor | OpenAI Codex | Gemini CLI (`v0.26+`) | Windsurf (Cascade) | GitHub Copilot |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Rules** | **Native:** `CLAUDE.md` (root/subdir) & `.claude/rules/*.md` | **Native:** `.cursor/rules/*.mdc` (`alwaysApply: true`) & `AGENTS.md`. *(Legacy `.cursorrules` still read, deprecated)* | **Native:** `AGENTS.md` (walked from repo root to `$CWD`) | **Native:** `GEMINI.md` (active open-source CLI; `AGENTS.md` configurable via `settings.json`) | **Native:** `.windsurf/rules/*.md` (`trigger: always_on`, 12k-char cap; newer builds also read `.devin/rules/`) & `AGENTS.md`. *(Legacy `.windsurfrules` deprecated)* | **Native:** `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md`, & `AGENTS.md` (agent mode) |
| **Skills (`SKILL.md`)** | **Native:** `.claude/skills/<name>/SKILL.md` | **Native:** `.cursor/skills/` or `.agents/skills/` | **Native:** `.agents/skills/` or `.codex/skills/` | **Native:** `.gemini/skills/` or `.agents/skills/` | **Native:** `.windsurf/skills/` or `.agents/skills/` | **Native:** `.github/skills/` or `.agents/skills/` |
| **Agents / Subagents** | **Native:** `.claude/agents/<name>.md` | **Native:** `.cursor/agents/<name>.md` | **Native (TOML):** `.codex/agents/<name>.toml` (requires `subagents = true` in `config.toml`) | **Native:** `.gemini/agents/<name>.md` | **Unsupported natively:** Cascade runs a single stream; use manual `@agents/<name>.md` references | **Native:** `.github/agents/<name>.agent.md` |
| **Workflows** | **Manual setup:** Invoke stage skills (`/spec`, `/tdd`) or reference `@workflows/<name>.md` | **Manual setup:** Invoke skills (`/spec`) or reference `@workflows/<name>.md` (`.cursor/commands/` merged into Skills) | **Manual setup:** Invoke `$skill-name` or reference `workflows/<name>.md` | **Manual setup:** Reference `@workflows/<name>.md` or wrap in `.gemini/commands/*.toml` | **Native:** `.windsurf/workflows/<name>.md` (run via `/feature`, `/bugfix`, `/refactor`) | **Native (Prompts):** `.github/prompts/<name>.prompt.md` (run via `/feature`, `/bugfix`, `/refactor`) |
| **Pre-Command Hooks** | **Native:** `.claude/settings.json` (`PreToolUse`, exit `2`) | **Native (v1.7+):** `.cursor/hooks.json` (`beforeShellExecution`, JSON `"deny"`) | **Native (Manual trust):** `.codex/hooks.json` (`PreToolUse`, exit `2`; run `/hooks` once to trust) | **Native:** `.gemini/settings.json` (`BeforeTool`, fingerprinted script, exit `2`) | **Native:** `.windsurf/hooks.json` (`pre_run_command`, exit `2`) | **Native:** `.github/hooks/*.json` (`preToolUse`, JSON `"permissionDecision": "deny"`) |

---

## Installation

### Option A: Install Skills via `npx skills` (Recommended for Skills)

Requires Node.js >= 22.20 (`skills` CLI). Install **all 14 skills** or pick **a single skill**:

```bash
# Install all 14 skills (interactive agent detection)
npx skills add iamujjwalsinha/senior-dev-kit

# Or adopt a single skill without the rest of the kit
npx skills add iamujjwalsinha/senior-dev-kit --skill tdd

# Or install globally across all your repositories (-g)
npx skills add iamujjwalsinha/senior-dev-kit -g
```

Target a specific coding tool explicitly with `-a`:

```bash
npx skills add iamujjwalsinha/senior-dev-kit -a claude-code
npx skills add iamujjwalsinha/senior-dev-kit -a cursor
npx skills add iamujjwalsinha/senior-dev-kit -a codex
npx skills add iamujjwalsinha/senior-dev-kit -a gemini-cli
npx skills add iamujjwalsinha/senior-dev-kit -a windsurf
npx skills add iamujjwalsinha/senior-dev-kit -a github-copilot
```

---

### Option B: Per-Tool Setup (Rules, Skills, Agents, Workflows & Hook)

Clone `senior-dev-kit` once, then copy the pieces you want into your target project (`/path/to/your-app`):

```bash
git clone https://github.com/iamujjwalsinha/senior-dev-kit.git /tmp/senior-dev-kit
```

#### Claude Code
```bash
cd /path/to/your-app
cp /tmp/senior-dev-kit/CLAUDE.md ./CLAUDE.md
mkdir -p .claude/skills .claude/agents .claude/hooks
cp -R /tmp/senior-dev-kit/skills/* .claude/skills/                  # or copy one skill: cp -R .../skills/tdd .claude/skills/
cp /tmp/senior-dev-kit/adapters/claude/agents/*.md .claude/agents/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .claude/hooks/
# Merge hooks/configs/claude-settings.json into .claude/settings.json (or copy directly if new):
cp /tmp/senior-dev-kit/hooks/configs/claude-settings.json .claude/settings.json
```

#### Cursor
```bash
cd /path/to/your-app
mkdir -p .cursor/rules .cursor/skills .cursor/agents .cursor/hooks
cp /tmp/senior-dev-kit/adapters/cursor/rules/senior-dev-kit.mdc .cursor/rules/
# (Legacy Cursor versions only: cp /tmp/senior-dev-kit/adapters/cursor/.cursorrules ./.cursorrules)
cp -R /tmp/senior-dev-kit/skills/* .cursor/skills/
cp /tmp/senior-dev-kit/adapters/cursor/agents/*.md .cursor/agents/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .cursor/hooks/
cp /tmp/senior-dev-kit/hooks/configs/cursor-hooks.json .cursor/hooks.json
```

#### OpenAI Codex
```bash
cd /path/to/your-app
cp /tmp/senior-dev-kit/AGENTS.md ./AGENTS.md
mkdir -p .agents/skills .codex/agents .codex/hooks
cp -R /tmp/senior-dev-kit/skills/* .agents/skills/
cp /tmp/senior-dev-kit/adapters/codex/agents/*.toml .codex/agents/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .codex/hooks/
cp /tmp/senior-dev-kit/hooks/configs/codex-hooks.json .codex/hooks.json
# Note: Enable `[features] subagents = true` in ~/.codex/config.toml and run `/hooks` once in Codex CLI to trust project hooks.
```

#### Gemini CLI
```bash
cd /path/to/your-app
cp /tmp/senior-dev-kit/GEMINI.md ./GEMINI.md
mkdir -p .gemini/skills .gemini/agents .gemini/hooks
cp -R /tmp/senior-dev-kit/skills/* .gemini/skills/
cp /tmp/senior-dev-kit/adapters/gemini/agents/*.md .gemini/agents/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .gemini/hooks/
# Merge hooks/configs/gemini-settings.json into .gemini/settings.json (or copy if new):
cp /tmp/senior-dev-kit/hooks/configs/gemini-settings.json .gemini/settings.json
```

#### Windsurf (Cascade)
```bash
cd /path/to/your-app
mkdir -p .windsurf/rules .windsurf/skills .windsurf/workflows .windsurf/hooks
cp /tmp/senior-dev-kit/adapters/windsurf/rules/senior-dev-kit.md .windsurf/rules/
# (Legacy Windsurf versions only: cp /tmp/senior-dev-kit/adapters/windsurf/.windsurfrules ./.windsurfrules)
cp -R /tmp/senior-dev-kit/skills/* .windsurf/skills/
cp /tmp/senior-dev-kit/adapters/windsurf/workflows/*.md .windsurf/workflows/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .windsurf/hooks/
chmod +x .windsurf/hooks/destructive-command-guard.py
cp /tmp/senior-dev-kit/hooks/configs/windsurf-hooks.json .windsurf/hooks.json
# Optional: copy `agents/*.md` to `agents/` and reference `@agents/reviewer.md` in Cascade prompts.
```

#### GitHub Copilot
```bash
cd /path/to/your-app
mkdir -p .github/skills .github/agents .github/prompts .github/hooks
cp /tmp/senior-dev-kit/adapters/copilot/copilot-instructions.md .github/copilot-instructions.md
cp -R /tmp/senior-dev-kit/skills/* .github/skills/
cp /tmp/senior-dev-kit/adapters/copilot/agents/*.agent.md .github/agents/
cp /tmp/senior-dev-kit/adapters/copilot/prompts/*.prompt.md .github/prompts/
cp /tmp/senior-dev-kit/hooks/destructive-command-guard.py .github/hooks/
cp /tmp/senior-dev-kit/hooks/configs/copilot-hooks.json .github/hooks/destructive-command-guard.json
```

*(Also copy `workflows/` into your repo if you want agents without native workflow directories—Claude Code, Cursor, Codex, Gemini CLI—to follow `@workflows/feature.md` directly.)*

---

## Quick Start: One Feature From Idea to PR

Suppose you want to add **idempotency-key support to `POST /v1/payments`** in an existing API service, following [`workflows/feature.md`](./workflows/feature.md):

1. **Idea ([`interview`](./skills/interview/SKILL.md))**
   > *"Use `interview` to help me add `Idempotency-Key` support to `POST /v1/payments`."*
   - The agent inspects your payment route, DB schema, and middleware *first*, then asks 3 targeted questions (TTL window, behavior on payload mismatch with same key, and concurrent in-flight lock response) with concrete recommended defaults. Zero source files touched.

2. **Spec ([`spec`](./skills/spec/SKILL.md))**
   > *"Draft the `spec` from our decisions."*
   - Writes `docs/specs/2026-12-23-payments-idempotency.md` defining `Problem`, `Non-Goals` (no retroactive batch endpoints), exact `Idempotency-Key` header limits, `409 Conflict` on concurrent in-flight duplicate, `422 Unprocessable Entity` on payload hash mismatch, and falsifiable `Given / When / Then` acceptance criteria. Stops for your approval.

3. **Plan ([`plan`](./skills/plan/SKILL.md) + optional [`worktree`](./skills/worktree/SKILL.md))**
   > *"Create a `worktree` for `feat/payments-idempotency` and write the `plan`."*
   - Creates `../api-wt-payments-idempotency`, runs baseline tests (`exit 0`), and writes `docs/plans/2026-12-23-payments-idempotency.md` with 4 atomic tasks—each naming exact files and `Verify` test commands—plus migration rollback steps. Stops for approval.

4. **Build ([`tdd`](./skills/tdd/SKILL.md))**
   > *"Execute the approved plan using `tdd`."*
   - Loops task by task: writes one failing test for replay caching, runs pytest/vitest to observe the expected failure, writes minimal storage + middleware logic, proves green, refactors while green, and repeats for `409` in-flight locking and `422` payload mismatch.

5. **Test ([`verify`](./skills/verify/SKILL.md))**
   > *"Run `verify`."*
   - Runs build, typechecker, linter, and full test suite fresh after the final edit, checks `git status` for stray artifacts, and outputs a `Verification Receipt` mapping every spec acceptance criterion to its passing test command and exit code `0`.

6. **Review ([`scope-check`](./skills/scope-check/SKILL.md) + [`code-review`](./skills/code-review/SKILL.md) + [`security-check`](./skills/security-check/SKILL.md))**
   > *"Run `scope-check`, `code-review`, and `security-check` against `main`."* (or delegate to [`reviewer`](./agents/reviewer.md) and [`security-auditor`](./agents/security-auditor.md))
   - Confirms zero drive-by edits, checks cross-tenant key scoping (`tenant_id + idempotency_key` so Tenant B cannot replay Tenant A's payment response!), and re-runs `verify` after any fix.

7. **Ship ([`ship`](./skills/ship/SKILL.md))**
   > *"Prepare and open the PR with `ship`."*
   - Stages only in-scope files, confirms before pushing `feat/payments-idempotency`, and drafts/opens a PR containing `Summary`, linked spec/plan paths, the pasted `Verification Receipt`, and migration rollback instructions.

---

## Inspired By

`senior-dev-kit` was written from scratch after studying workflow concepts across the open-source agent engineering ecosystem (see [`THIRD_PARTY_NOTICES.md`](./THIRD_PARTY_NOTICES.md) for license details):

- [obra/superpowers](https://github.com/obra/superpowers) — disciplined end-to-end agent workflows, TDD, systematic debugging, and Git worktrees
- [mattpocock/skills](https://github.com/mattpocock/skills) — small, user-owned composable skills for interviews, specs, vertical tickets, and handoffs
- [garrytan/gstack](https://github.com/garrytan/gstack) — destructive-command safety guards, adversarial review/QA gates, and evidence-backed PRs
- [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) — combining rules, skills, specialist agents, security checks, and deterministic hooks
- [open-gsd/gsd-core](https://github.com/open-gsd/gsd-core) — preventing context rot with compact standing rules and disk-backed atomic plans
- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) — mapping production engineering quality gates across the SDLC
- [anthropics/skills](https://github.com/anthropics/skills) & [agentskills.io](https://agentskills.io) — the open `SKILL.md` progressive-disclosure format
- [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) — minimal behavioral guardrails against assumptions and bloated diffs
- [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) — cross-tool skill layouts and `npx skills` portability
- [Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) — local Git diff scope-creep detection and commit-history archaeology

---

## About the Maintainer

- **Maintainer:** Ujjwal Sinha ([@iamujjwalsinha](https://github.com/iamujjwalsinha))
- **Why I built this:** I wanted AI coding tools to work the way senior engineers actually ship software: clarify first, keep diffs small, prove every change with real test output, and work across whichever agent or IDE a team uses without locking into a bloated framework.

---

## Contributing & License

Contributions are welcome—please read [`CONTRIBUTING.md`](./CONTRIBUTING.md) for line-count budgets, single-home linking rules, and required check scripts before opening a PR.

Licensed under the [MIT License](./LICENSE).
