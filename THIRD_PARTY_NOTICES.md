# Third-Party Notices

`senior-dev-kit` is released under the [MIT License](./LICENSE).

## v1 Originality Statement

All rules, skills, agent specifications, workflows, hook scripts, adapter generators, and documentation in `senior-dev-kit` v1 were written from scratch. No text, code, scripts, names, or branding were copied or adapted from third-party repositories.

## Conceptual Inspirations & Upstream Licenses

The following open-source projects were studied for software engineering workflow concepts and cross-tool conventions only:

| Project | Upstream License | Concepts Studied |
| :--- | :--- | :--- |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | End-to-end agentic methodology, strict TDD loops, root-cause debugging, Git worktrees, completion verification |
| [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | Small composable skills, discovery interviews, specs, vertical ticket slicing, session handoffs |
| [garrytan/gstack](https://github.com/garrytan/gstack) | MIT (with `NOTICE.md`) | Pre-execution destructive-command guardrails, structured QA/review gates, evidence-carrying pull requests |
| [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) | MIT | Layering probabilistic rules/skills/agents with deterministic lifecycle hooks and security checks |
| [open-gsd/gsd-core](https://github.com/open-gsd/gsd-core) | MIT | Preventing context rot through compact always-loaded context, disk-backed atomic plans, and fresh subagent contexts |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | Production SDLC quality gates and tests-as-proof standards |
| [anthropics/skills](https://github.com/anthropics/skills) & [agentskills.io](https://agentskills.io/specification) | Mixed / Apache-2.0 reference skills | Open `SKILL.md` frontmatter and progressive-disclosure directory specification |
| [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | MIT | Minimal always-on behavioral guardrails (explicit assumptions, surgical diffs, verification loops) |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) & [VoltAgent/skills](https://github.com/VoltAgent/skills) | MIT | Cross-tool skill directory layout and `npx skills add` packaging conventions |
| [Shubhamsaboo/awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) | Apache-2.0 | Local Git diff scope-creep analysis and commit-history archaeology concepts |

## Future Contributions Policy

Contributors must write contributions from scratch. If a future pull request adapts any permissively licensed (MIT, BSD, Apache-2.0) code or text rather than writing independently, the pull request must preserve all required upstream copyright, license, and `NOTICE` texts in a dedicated section below before merge.
