#!/usr/bin/env python3
"""Synchronize derived rule, agent, and workflow files from canonical sources.

Usage:
    python3 scripts/sync.py          # Generate all derived files
    python3 scripts/sync.py --check  # Verify zero drift and enforce line/format budgets
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANONICAL_RULES = ROOT / "rules" / "core.md"

RULES_MAX_LINES = 60
SKILL_MAX_LINES = 150
WINDSURF_MAX_CHARS = 12000

MD_GENERATED_NOTICE = (
    "<!-- Generated from rules/core.md by scripts/sync.py. "
    "Do not edit directly; edit rules/core.md and run `python3 scripts/sync.py`. -->\n\n"
)
HASH_GENERATED_NOTICE = (
    "# Generated from rules/core.md by scripts/sync.py. "
    "Do not edit directly; edit rules/core.md and run `python3 scripts/sync.py`.\n\n"
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple single-line YAML frontmatter (`key: value`) and return (meta, body)."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw_meta = text[4:end]
    body = text[end + 5 :].lstrip("\n")
    meta: dict[str, str] = {}
    for line in raw_meta.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


MD_LINK_RE = re.compile(r"(\[[^\]]+\]\()([^)]+)(\))")


def rewrite_relative_links(body: str, src_file: Path, dest_file: Path, copilot_agents: bool = False) -> str:
    """Rebase relative Markdown file links when copying canonical docs into nested adapter folders."""

    def _replace(match: re.Match[str]) -> str:
        prefix, target, suffix = match.group(1), match.group(2).strip(), match.group(3)
        if (
            not target
            or target.startswith(("#", "http://", "https://", "mailto:", "file://"))
        ):
            return match.group(0)
        path_part, sep, anchor = target.partition("#")
        abs_target = (src_file.parent / path_part).resolve()
        # In adapters/copilot/agents/*.agent.md, sibling canonical agent links point to the derived .agent.md
        if copilot_agents and abs_target.parent == (ROOT / "agents") and abs_target.suffix == ".md":
            abs_target = dest_file.parent / f"{abs_target.stem}.agent.md"
        elif dest_file.parent != src_file.parent and abs_target.parent == (ROOT / "agents") and src_file.parent == (ROOT / "agents"):
            abs_target = dest_file.parent / abs_target.name
        rel_new = os.path.relpath(abs_target, dest_file.parent).replace(os.sep, "/")
        if not rel_new.startswith("."):
            rel_new = f"./{rel_new}"
        rebuilt = f"{rel_new}{sep}{anchor}" if sep else rel_new
        return f"{prefix}{rebuilt}{suffix}"

    return MD_LINK_RE.sub(_replace, body)


def toml_escape_multiline(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    return f'"""\n{escaped.rstrip()}\n"""'


def toml_escape_str(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_rule_outputs(core_text: str) -> dict[Path, str]:
    body = core_text.strip() + "\n"
    md_derived = MD_GENERATED_NOTICE + body
    legacy_derived = HASH_GENERATED_NOTICE + body

    cursor_mdc = (
        "---\n"
        "description: Core senior engineering standards (clarify, surgical diffs, verification evidence)\n"
        "alwaysApply: true\n"
        "---\n\n"
        + MD_GENERATED_NOTICE
        + body
    )

    windsurf_md = (
        "---\n"
        "trigger: always_on\n"
        "---\n\n"
        + MD_GENERATED_NOTICE
        + body
    )

    return {
        ROOT / "AGENTS.md": md_derived,
        ROOT / "CLAUDE.md": md_derived,
        ROOT / "GEMINI.md": md_derived,
        ROOT / "adapters" / "cursor" / "rules" / "senior-dev-kit.mdc": cursor_mdc,
        ROOT / "adapters" / "cursor" / ".cursorrules": legacy_derived,
        ROOT / "adapters" / "windsurf" / "rules" / "senior-dev-kit.md": windsurf_md,
        ROOT / "adapters" / "windsurf" / ".windsurfrules": legacy_derived,
        ROOT / "adapters" / "copilot" / "copilot-instructions.md": md_derived,
    }


def build_agent_outputs() -> dict[Path, str]:
    agents_dir = ROOT / "agents"
    outputs: dict[Path, str] = {}
    if not agents_dir.is_dir():
        return outputs

    for src in sorted(agents_dir.glob("*.md")):
        raw = src.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        name = meta.get("name", src.stem)
        description = meta.get("description", f"{name} specialist agent")
        readonly = meta.get("readonly", "false").lower() == "true"

        notice = (
            f"<!-- Generated from agents/{src.name} by scripts/sync.py. "
            f"Edit agents/{src.name} instead. -->\n\n"
        )

        # Claude Code (.claude/agents/<name>.md)
        claude_dest = ROOT / "adapters" / "claude" / "agents" / f"{name}.md"
        claude_body = rewrite_relative_links(body.strip(), src, claude_dest)
        claude_tools = "Read, Grep, Glob, Bash" if readonly else "Read, Edit, Write, Grep, Glob, Bash"
        claude_md = (
            "---\n"
            f"name: {name}\n"
            f"description: {description}\n"
            f"tools: {claude_tools}\n"
            "---\n\n"
            + notice
            + claude_body
            + "\n"
        )
        outputs[claude_dest] = claude_md

        # Cursor (.cursor/agents/<name>.md)
        cursor_dest = ROOT / "adapters" / "cursor" / "agents" / f"{name}.md"
        cursor_body = rewrite_relative_links(body.strip(), src, cursor_dest)
        cursor_md = (
            "---\n"
            f"name: {name}\n"
            f"description: {description}\n"
            f"readonly: {'true' if readonly else 'false'}\n"
            "---\n\n"
            + notice
            + cursor_body
            + "\n"
        )
        outputs[cursor_dest] = cursor_md

        # Gemini CLI (.gemini/agents/<name>.md)
        gemini_dest = ROOT / "adapters" / "gemini" / "agents" / f"{name}.md"
        gemini_body = rewrite_relative_links(body.strip(), src, gemini_dest)
        gemini_md = (
            "---\n"
            f"name: {name}\n"
            f"description: {description}\n"
            "---\n\n"
            + notice
            + gemini_body
            + "\n"
        )
        outputs[gemini_dest] = gemini_md

        # GitHub Copilot (.github/agents/<name>.agent.md)
        copilot_dest = ROOT / "adapters" / "copilot" / "agents" / f"{name}.agent.md"
        copilot_body = rewrite_relative_links(body.strip(), src, copilot_dest, copilot_agents=True)
        copilot_tools = '["read", "search", "execute"]' if readonly else '["read", "edit", "search", "execute"]'
        copilot_md = (
            "---\n"
            f"name: {name}\n"
            f"description: {toml_escape_str(description)}\n"
            f"tools: {copilot_tools}\n"
            "---\n\n"
            + notice
            + copilot_body
            + "\n"
        )
        outputs[copilot_dest] = copilot_md

        # OpenAI Codex (.codex/agents/<name>.toml)
        sandbox = "read-only" if readonly else "workspace-write"
        codex_toml = (
            f"# Generated from agents/{src.name} by scripts/sync.py. Edit agents/{src.name} instead.\n"
            f"name = {toml_escape_str(name)}\n"
            f"description = {toml_escape_str(description)}\n"
            f"sandbox_mode = {toml_escape_str(sandbox)}\n\n"
            f"developer_instructions = {toml_escape_multiline(body.strip())}\n"
        )
        outputs[ROOT / "adapters" / "codex" / "agents" / f"{name}.toml"] = codex_toml

    return outputs


def build_workflow_outputs() -> dict[Path, str]:
    workflows_dir = ROOT / "workflows"
    outputs: dict[Path, str] = {}
    if not workflows_dir.is_dir():
        return outputs

    for src in sorted(workflows_dir.glob("*.md")):
        raw = src.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        name = meta.get("name", src.stem)
        description = meta.get("description", f"{name} SDLC workflow")
        notice = (
            f"<!-- Generated from workflows/{src.name} by scripts/sync.py. "
            f"Edit workflows/{src.name} instead. -->\n\n"
        )

        # Windsurf (.windsurf/workflows/<name>.md)
        windsurf_dest = ROOT / "adapters" / "windsurf" / "workflows" / f"{name}.md"
        windsurf_body = rewrite_relative_links(body.strip(), src, windsurf_dest)
        windsurf_wf = (
            "---\n"
            f"description: {description}\n"
            "---\n\n"
            + notice
            + windsurf_body
            + "\n"
        )
        outputs[windsurf_dest] = windsurf_wf

        # GitHub Copilot (.github/prompts/<name>.prompt.md)
        copilot_dest = ROOT / "adapters" / "copilot" / "prompts" / f"{name}.prompt.md"
        copilot_body = rewrite_relative_links(body.strip(), src, copilot_dest)
        copilot_prompt = (
            "---\n"
            f"description: {toml_escape_str(description)}\n"
            'agent: "agent"\n'
            "---\n\n"
            + notice
            + copilot_body
            + "\n"
        )
        outputs[copilot_dest] = copilot_prompt

    return outputs


def validate_budgets_and_skills(rule_outputs: dict[Path, str]) -> list[str]:
    errors: list[str] = []

    core_lines = len(CANONICAL_RULES.read_text(encoding="utf-8").splitlines())
    if core_lines >= RULES_MAX_LINES:
        errors.append(
            f"rules/core.md has {core_lines} lines (must be < {RULES_MAX_LINES})"
        )

    for path, content in rule_outputs.items():
        rel = path.relative_to(ROOT)
        line_count = len(content.splitlines())
        if line_count >= RULES_MAX_LINES:
            errors.append(
                f"{rel} has {line_count} lines (must be < {RULES_MAX_LINES})"
            )
        if "windsurf" in str(rel) and len(content) > WINDSURF_MAX_CHARS:
            errors.append(
                f"{rel} has {len(content)} chars (exceeds Windsurf {WINDSURF_MAX_CHARS} limit)"
            )

    skills_dir = ROOT / "skills"
    if skills_dir.is_dir():
        name_re = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            rel = skill_md.relative_to(ROOT)
            text = skill_md.read_text(encoding="utf-8")
            lines = text.splitlines()
            if len(lines) >= SKILL_MAX_LINES:
                errors.append(
                    f"{rel} has {len(lines)} lines (must be < {SKILL_MAX_LINES})"
                )
            meta, body = parse_frontmatter(text)
            folder = skill_md.parent.name
            if meta.get("name") != folder:
                errors.append(
                    f"{rel} frontmatter name={meta.get('name')!r} does not match folder {folder!r}"
                )
            if not name_re.match(meta.get("name", "")):
                errors.append(f"{rel} has invalid skill name {meta.get('name')!r}")
            desc = meta.get("description", "")
            if not desc or len(desc) > 1024:
                errors.append(f"{rel} has missing or >1024-char description")
            for required_heading in ("## Steps", "## Pitfalls", "## Verification"):
                if required_heading not in body:
                    errors.append(f"{rel} is missing required section {required_heading!r}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check for drift and validate budgets without writing files",
    )
    args = parser.parse_args()

    if not CANONICAL_RULES.is_file():
        print(f"ERROR: Missing canonical rules file at {CANONICAL_RULES}", file=sys.stderr)
        return 1

    core_text = CANONICAL_RULES.read_text(encoding="utf-8")
    rule_outputs = build_rule_outputs(core_text)
    all_outputs: dict[Path, str] = {}
    all_outputs.update(rule_outputs)
    all_outputs.update(build_agent_outputs())
    all_outputs.update(build_workflow_outputs())

    errors = validate_budgets_and_skills(rule_outputs)

    if args.check:
        for path, expected in sorted(all_outputs.items()):
            rel = path.relative_to(ROOT)
            if not path.is_file():
                errors.append(f"Missing derived file: {rel}")
            else:
                actual = path.read_text(encoding="utf-8")
                if actual != expected:
                    errors.append(f"Drift detected in {rel} (re-run `python3 scripts/sync.py`)")
        if errors:
            for err in errors:
                print(f"FAIL: {err}", file=sys.stderr)
            return 1
        print(
            f"OK: {len(all_outputs)} derived files in sync; "
            f"line budgets and SKILL.md contracts verified."
        )
        return 0

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    for path, content in sorted(all_outputs.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
