#!/usr/bin/env python3
"""Pre-execution guard against destructive shell commands for AI coding agents.

Supports hook wire protocols for:
  - Claude Code (`PreToolUse`, exit 2 + stderr)
  - Cursor (`beforeShellExecution` / `preToolUse`, stdout JSON `permission: "deny"`)
  - OpenAI Codex (`PreToolUse`, exit 2 + stderr)
  - Gemini CLI (`BeforeTool`, stdout JSON `decision: "deny"` + exit 2 + stderr)
  - Windsurf (`pre_run_command`, exit 2 + stderr; auto-detected from `tool_info.command_line`)
  - GitHub Copilot (`preToolUse`, stdout JSON `permissionDecision: "deny"`)

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
from dataclasses import dataclass
from typing import Any

SHELL_TOOL_NAMES = {
    "bash",
    "sh",
    "zsh",
    "shell",
    "terminal",
    "run_shell_command",
    "run_command",
    "execute_command",
    "cmd",
    "powershell",
}

WRAPPER_BINARIES = {"sudo", "env", "command", "nohup", "time", "nice", "stdbuf"}
SHELL_BINARIES = {"sh", "bash", "zsh", "dash", "ksh"}
PIPE_INTERPRETERS = SHELL_BINARIES | {
    "python",
    "python3",
    "node",
    "perl",
    "ruby",
    "php",
}

PROTECTED_RM_TARGETS = {
    "/",
    "/*",
    "~",
    "~/",
    "~/*",
    "$home",
    "${home}",
    ".",
    "./",
    "..",
    "../",
    "*",
    ".git",
    ".git/",
}

PROTECTED_SYSTEM_PREFIXES = (
    "/bin",
    "/sbin",
    "/usr",
    "/etc",
    "/var",
    "/lib",
    "/lib64",
    "/boot",
    "/dev",
    "/proc",
    "/sys",
    "/root",
    "/home",
    "/Users",
    "/System",
    "/Library",
    "/Applications",
    "/opt",
)

SQL_DESTRUCTIVE_RE = re.compile(
    r"\b(?:"
    r"DROP\s+(?:DATABASE|SCHEMA|TABLE|INDEX|VIEW)\b"
    r"|TRUNCATE\s+(?:TABLE\s+)?[A-Za-z0-9_.\"`\[]+"
    r"|FLUSHALL\b|FLUSHDB\b"
    r")",
    re.IGNORECASE,
)

SQL_UNBOUNDED_DELETE_RE = re.compile(
    r"\bDELETE\s+FROM\s+[A-Za-z0-9_.\"`\[]+(?:\s*;|\s*$)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Violation:
    rule_id: str
    reason: str


def split_shell_segments(cmd: str) -> list[tuple[str, str]]:
    """Split a shell command outside quotes into (separator_before, segment) pairs."""
    segments: list[tuple[str, str]] = []
    buf: list[str] = []
    sep_before = ""
    in_single = False
    in_double = False
    escaped = False
    i = 0
    n = len(cmd)

    while i < n:
        ch = cmd[i]
        if escaped:
            buf.append(ch)
            escaped = False
            i += 1
            continue
        if ch == "\\" and not in_single:
            buf.append(ch)
            escaped = True
            i += 1
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
            i += 1
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
            i += 1
            continue

        if not in_single and not in_double:
            two = cmd[i : i + 2]
            if two in ("&&", "||"):
                seg = "".join(buf).strip()
                if seg:
                    segments.append((sep_before, seg))
                buf = []
                sep_before = two
                i += 2
                continue
            if ch in (";", "|", "\n"):
                seg = "".join(buf).strip()
                if seg:
                    segments.append((sep_before, seg))
                buf = []
                sep_before = "|" if ch == "|" else ";"
                i += 1
                continue

        buf.append(ch)
        i += 1

    tail = "".join(buf).strip()
    if tail:
        segments.append((sep_before, tail))
    return segments


def extract_subshells(cmd: str) -> list[str]:
    """Extract simple $(...) and `...` subshell contents for recursive inspection."""
    results: list[str] = []
    for match in re.finditer(r"\$\(([^()]+)\)", cmd):
        results.append(match.group(1))
    for match in re.finditer(r"`([^`]+)`", cmd):
        results.append(match.group(1))
    return results


def tokenize_segment(seg: str) -> list[str]:
    stripped = seg.strip()
    while stripped.startswith("(") and stripped.endswith(")"):
        stripped = stripped[1:-1].strip()
    try:
        tokens = shlex.split(stripped, posix=True)
    except ValueError:
        tokens = stripped.split()
    return tokens


def strip_wrappers(tokens: list[str]) -> list[str]:
    """Strip leading ENV=val assignments and sudo/env/command wrappers."""
    idx = 0
    n = len(tokens)
    while idx < n:
        tok = tokens[idx]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=.*", tok):
            idx += 1
            continue
        base = os.path.basename(tok)
        if base in WRAPPER_BINARIES:
            idx += 1
            # Skip wrapper flags such as `sudo -u root` or `env -i`
            while idx < n and tokens[idx].startswith("-"):
                flag = tokens[idx]
                idx += 1
                if base == "sudo" and flag in ("-u", "-g", "-C", "-D", "-R", "-p"):
                    idx += 1
                elif base == "env" and flag in ("-u", "-C", "-S"):
                    idx += 1
            continue
        break
    return tokens[idx:]


def is_protected_rm_path(target: str) -> bool:
    norm = target.strip()
    if norm.lower() in PROTECTED_RM_TARGETS:
        return True
    # Normalize trailing slashes except root "/"
    cleaned = norm.rstrip("/") or "/"
    if cleaned in ("/", "~", ".", "..", ".git") or cleaned.endswith("/.git"):
        return True
    if cleaned.startswith("../") or cleaned.startswith("~/") or cleaned.lower().startswith("$home/"):
        # Allow neither home-root wipes nor parent-directory escapes
        if cleaned in ("~/", "../") or cleaned.count("/") <= 1 and cleaned.startswith(".."):
            return True
    if cleaned.startswith("/"):
        # Allow safe temp directories (/tmp/..., /var/tmp/..., /private/tmp/...), block system/home roots
        if cleaned.startswith(("/tmp/", "/var/tmp/", "/private/tmp/", "/private/var/folders/")):
            return False
        for prefix in PROTECTED_SYSTEM_PREFIXES:
            if cleaned == prefix:
                return True
        # Top-level root path like `/foo` or `/Users/alice`
        parts = [p for p in cleaned.split("/") if p]
        if len(parts) <= 2 and parts and parts[0] in ("Users", "home"):
            return True
        if len(parts) <= 1:
            return True
    return False


def check_rm(args: list[str]) -> Violation | None:
    recursive = False
    targets: list[str] = []
    after_double_dash = False
    for arg in args:
        if not after_double_dash and arg == "--":
            after_double_dash = True
            continue
        if not after_double_dash and arg.startswith("-"):
            if arg == "--no-preserve-root":
                return Violation("FS_CATASTROPHIC_RM", "`rm --no-preserve-root` is prohibited.")
            if arg in ("--recursive",):
                recursive = True
            elif not arg.startswith("--") and ("r" in arg or "R" in arg):
                recursive = True
            continue
        targets.append(arg)

    for target in targets:
        if target in ("/", "/*", "~", "~/", "$HOME", "${HOME}", ".git", ".git/"):
            return Violation(
                "FS_CATASTROPHIC_RM",
                f"Refusing `rm` against protected target `{target}`.",
            )
        if recursive and is_protected_rm_path(target):
            return Violation(
                "FS_CATASTROPHIC_RM",
                f"Refusing recursive `rm` on protected or broad path `{target}`.",
            )
    return None


def check_git(args: list[str]) -> Violation | None:
    # Skip global git options like `-C <path>`, `-c key=val`, `--git-dir=...`
    idx = 0
    n = len(args)
    while idx < n and args[idx].startswith("-"):
        opt = args[idx]
        idx += 1
        if opt in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") and idx < n:
            idx += 1
    if idx >= n:
        return None

    sub = args[idx]
    rest = args[idx + 1 :]

    if sub == "reset":
        if "--hard" in rest or "--merge" in rest:
            return Violation(
                "GIT_HARD_RESET",
                "`git reset --hard/--merge` permanently discards uncommitted changes.",
            )

    elif sub == "clean":
        for tok in rest:
            if tok == "--force" or (tok.startswith("-") and not tok.startswith("--") and "f" in tok):
                return Violation(
                    "GIT_CLEAN_FORCE",
                    "`git clean -f` permanently deletes untracked files with no Git recovery path.",
                )

    elif sub == "push":
        for tok in rest:
            if tok in ("-f", "--force", "--force-with-lease", "--force-if-includes", "--mirror"):
                return Violation(
                    "GIT_FORCE_PUSH",
                    f"`git push {tok}` rewrites remote history; run manually after human confirmation.",
                )
            if tok == "--no-verify":
                return Violation(
                    "GIT_HOOK_BYPASS",
                    "`git push --no-verify` bypasses repository safety hooks.",
                )
            if tok.startswith("+") and len(tok) > 1 and not tok.startswith("+0"):
                return Violation(
                    "GIT_FORCE_PUSH",
                    f"Force refspec `{tok}` in `git push` rewrites remote history.",
                )
        if "--delete" in rest or "-d" in rest:
            for protected in ("main", "master", "production", "prod"):
                if protected in rest:
                    return Violation(
                        "GIT_PROTECTED_BRANCH_DELETE",
                        f"Deleting remote protected branch `{protected}` is blocked.",
                    )

    elif sub == "checkout":
        if "-f" in rest or "--force" in rest:
            return Violation(
                "GIT_DISCARD_WORKTREE",
                "`git checkout --force` discards local modifications.",
            )
        if "." in rest or ":/" in rest:
            if "--" in rest or rest[-1] in (".", ":/"):
                return Violation(
                    "GIT_DISCARD_WORKTREE",
                    "`git checkout -- .` wipes all unstaged working-tree edits.",
                )

    elif sub == "restore":
        staged_only = ("--staged" in rest or "-S" in rest) and "--worktree" not in rest and "-W" not in rest
        if not staged_only and ("." in rest or ":/" in rest or "*" in rest):
            return Violation(
                "GIT_DISCARD_WORKTREE",
                "`git restore .` wipes unstaged working-tree changes across the workspace.",
            )

    elif sub == "branch":
        if "-D" in rest:
            return Violation(
                "GIT_BRANCH_FORCE_DELETE",
                "`git branch -D` force-deletes unmerged commits; use `-d` or ask the user.",
            )

    elif sub == "commit":
        for tok in rest:
            if tok in ("--no-verify", "-n"):
                return Violation(
                    "GIT_HOOK_BYPASS",
                    "`git commit --no-verify` bypasses pre-commit checks.",
                )

    return None


def check_find(args: list[str]) -> Violation | None:
    has_delete = "-delete" in args
    has_exec_rm = False
    for i, tok in enumerate(args):
        if tok in ("-exec", "-execdir") and i + 1 < len(args):
            if os.path.basename(args[i + 1]) == "rm":
                has_exec_rm = True
    if not (has_delete or has_exec_rm):
        return None

    search_roots: list[str] = []
    for tok in args:
        if tok.startswith("-") or tok in ("(", ")", "!"):
            break
        search_roots.append(tok)
    if not search_roots:
        search_roots = ["."]

    for root in search_roots:
        if is_protected_rm_path(root):
            return Violation(
                "FS_FIND_DELETE",
                f"Refusing `find` with delete/rm across broad or protected root `{root}`.",
            )
    return None


def check_db_and_infra(prog: str, args: list[str], raw_segment: str) -> Violation | None:
    # Disk & filesystem formatting / raw block writes
    if prog.startswith("mkfs") or prog in ("wipefs", "fdisk", "parted", "sfdisk", "shred"):
        return Violation("SYS_DISK_WIPE", f"Disk/device destructive utility `{prog}` is blocked.")
    if prog == "diskutil" and any(
        sub in args for sub in ("eraseDisk", "eraseVolume", "partitionDisk", "deleteContainer")
    ):
        return Violation("SYS_DISK_WIPE", "`diskutil` erase/partition operations are blocked.")
    if prog == "dd" and any(a.startswith("of=/dev/") for a in args):
        return Violation("SYS_DISK_WIPE", "`dd` writing directly to `/dev/*` is blocked.")

    # Recursive chmod/chown hazards
    if prog in ("chmod", "chown"):
        recursive = "-R" in args or "--recursive" in args
        if prog == "chmod" and recursive and ("777" in args or "a+rwx" in args):
            return Violation("CHMOD_RECURSIVE_UNSAFE", "`chmod -R 777` compromises file permissions.")
        if recursive and any(is_protected_rm_path(a) for a in args if not a.startswith("-")):
            return Violation(
                "CHMOD_RECURSIVE_UNSAFE",
                f"Recursive `{prog}` against a system, home, or root path is blocked.",
            )

    # ORM / database CLI resets
    if prog in ("prisma", "npx", "pnpm", "yarn", "bunx"):
        joined = " ".join([prog, *args])
        if "prisma migrate reset" in joined or ("prisma db push" in joined and "--force-reset" in joined):
            return Violation("DB_DESTRUCTIVE_OP", "Prisma database reset destroys local/target data.")
        if "supabase db reset" in joined:
            return Violation("DB_DESTRUCTIVE_OP", "`supabase db reset` drops and recreates database data.")

    if prog == "supabase" and args[:2] == ["db", "reset"]:
        return Violation("DB_DESTRUCTIVE_OP", "`supabase db reset` drops and recreates database data.")

    if prog in ("rails", "rake", "bundle") and any(
        t in ("db:drop", "db:reset", "db:schema:load", "db:migrate:reset") for t in args
    ):
        return Violation("DB_DESTRUCTIVE_OP", "Destructive Rails database drop/reset task is blocked.")

    if (prog in ("python", "python3") or prog.endswith("manage.py")) and "flush" in args:
        if "manage.py" in prog or (args and args[0].endswith("manage.py")):
            return Violation("DB_DESTRUCTIVE_OP", "`manage.py flush` wipes database tables.")

    # Direct SQL CLI execution
    if prog in ("psql", "mysql", "mariadb", "sqlite3", "sqlcmd", "mongosh", "redis-cli", "clickhouse-client"):
        joined_args = " ".join(args)
        if SQL_DESTRUCTIVE_RE.search(joined_args) or SQL_UNBOUNDED_DELETE_RE.search(joined_args):
            return Violation(
                "DB_DESTRUCTIVE_OP",
                f"Destructive SQL/database command detected in `{prog}` invocation.",
            )

    # Cloud & container infrastructure destruction
    if prog in ("terraform", "tofu"):
        if "destroy" in args or ("-destroy" in args):
            return Violation("INFRA_DESTRUCTIVE_OP", f"`{prog} destroy` tears down live infrastructure.")
    if prog == "pulumi" and "destroy" in args:
        return Violation("INFRA_DESTRUCTIVE_OP", "`pulumi destroy` tears down stack resources.")
    if prog == "kubectl" and "delete" in args:
        if "namespace" in args or "ns" in args or "--all" in args or "-A" in args or "--all-namespaces" in args:
            return Violation(
                "INFRA_DESTRUCTIVE_OP",
                "Broad `kubectl delete` (namespace or `--all`) is blocked.",
            )
    if prog == "helm" and args and args[0] in ("uninstall", "delete"):
        return Violation("INFRA_DESTRUCTIVE_OP", f"`helm {args[0]}` removes deployed releases.")
    if prog == "aws" and args[:2] == ["s3", "rb"] and "--force" in args:
        return Violation("INFRA_DESTRUCTIVE_OP", "`aws s3 rb --force` deletes bucket and all objects.")
    if prog == "gcloud" and "delete" in args and "projects" in args:
        return Violation("INFRA_DESTRUCTIVE_OP", "`gcloud projects delete` tears down an entire GCP project.")
    if prog == "docker":
        if args[:2] == ["volume", "prune"] or (
            args[:2] == ["system", "prune"] and ("--volumes" in args or "-a" in args or "--all" in args)
        ):
            return Violation(
                "INFRA_DESTRUCTIVE_OP",
                "Destructive `docker` volume/system prune is blocked.",
            )

    return None


def analyze_command(cmd: str, depth: int = 0) -> Violation | None:
    if depth > 4 or not cmd or not cmd.strip():
        return None

    for sub in extract_subshells(cmd):
        violation = analyze_command(sub, depth + 1)
        if violation:
            return violation

    segments = split_shell_segments(cmd)
    prev_prog: str | None = None

    for sep, seg in segments:
        tokens = strip_wrappers(tokenize_segment(seg))
        if not tokens:
            prev_prog = None
            continue

        prog = os.path.basename(tokens[0])
        args = tokens[1:]

        # Detect `curl ... | bash` or `wget ... | sh`
        if sep == "|" and prev_prog in ("curl", "wget") and prog in PIPE_INTERPRETERS:
            return Violation(
                "PIPE_REMOTE_TO_SHELL",
                f"Piping `{prev_prog}` output directly into `{prog}` executes unreviewed remote code.",
            )

        # Nested shell execution: `bash -c "..."`, `sh -lc "..."`, `eval "..."`
        if prog in SHELL_BINARIES:
            for idx, arg in enumerate(args):
                if arg.startswith("-") and "c" in arg and not arg.startswith("--"):
                    if idx + 1 < len(args):
                        nested = analyze_command(args[idx + 1], depth + 1)
                        if nested:
                            return nested
        elif prog == "eval" and args:
            nested = analyze_command(" ".join(args), depth + 1)
            if nested:
                return nested
        elif prog == "xargs" and args:
            # Strip xargs flags and inspect the target utility
            x_idx = 0
            while x_idx < len(args) and args[x_idx].startswith("-"):
                flag = args[x_idx]
                x_idx += 1
                if flag in ("-I", "-L", "-n", "-P", "-s", "-d", "-a") and x_idx < len(args):
                    x_idx += 1
            if x_idx < len(args):
                nested = analyze_command(shlex.join(args[x_idx:]), depth + 1)
                if nested:
                    return nested

        if prog == "rm":
            v = check_rm(args)
            if v:
                return v
        elif prog == "git":
            v = check_git(args)
            if v:
                return v
        elif prog == "find":
            v = check_find(args)
            if v:
                return v

        v = check_db_and_infra(prog, args, seg)
        if v:
            return v

        prev_prog = prog

    return None


def detect_tool_and_command(payload: dict[str, Any], forced_tool: str) -> tuple[str, str | None]:
    """Return (resolved_tool, command_or_None). None means non-shell event -> allow."""
    # Check explicit tool name when present so Edit/Write/Read calls never false-positive
    raw_tool_name = payload.get("tool_name") or payload.get("toolName")
    if isinstance(raw_tool_name, str) and raw_tool_name.strip():
        if raw_tool_name.strip().lower() not in SHELL_TOOL_NAMES:
            return forced_tool, None

    # Windsurf: {"tool_info": {"command_line": "..."}}
    tool_info = payload.get("tool_info")
    if isinstance(tool_info, dict) and "command_line" in tool_info:
        resolved = "windsurf" if forced_tool == "auto" else forced_tool
        cmd = tool_info.get("command_line")
        return resolved, cmd if isinstance(cmd, str) else None

    # GitHub Copilot: {"toolName": "bash", "toolArgs": {"command": "..."} or JSON string}
    if "toolArgs" in payload:
        resolved = "copilot" if forced_tool == "auto" else forced_tool
        tool_args = payload.get("toolArgs")
        if isinstance(tool_args, str):
            try:
                tool_args = json.loads(tool_args)
            except ValueError:
                return resolved, tool_args
        if isinstance(tool_args, dict):
            cmd = tool_args.get("command") or tool_args.get("cmd")
            return resolved, cmd if isinstance(cmd, str) else None
        return resolved, None

    # Claude Code / Codex / Gemini CLI / Cursor preToolUse: {"tool_input": {"command": "..."}}
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        resolved = "claude" if forced_tool == "auto" else forced_tool
        cmd = tool_input.get("command") or tool_input.get("cmd")
        return resolved, cmd if isinstance(cmd, str) else None

    # Cursor beforeShellExecution: {"command": "...", "cwd": "..."}
    if "command" in payload and isinstance(payload.get("command"), str):
        resolved = "cursor" if forced_tool == "auto" else forced_tool
        return resolved, payload["command"]

    resolved = "claude" if forced_tool == "auto" else forced_tool
    return resolved, None


def emit_denial(tool: str, violation: Violation, command: str) -> int:
    msg = (
        f"[senior-dev-kit:{violation.rule_id}] Blocked destructive command: {violation.reason} "
        f"Ask the user to confirm and run intentional destructive operations manually."
    )

    if tool == "cursor":
        print(
            json.dumps(
                {
                    "permission": "deny",
                    "userMessage": msg,
                    "agentMessage": msg,
                }
            )
        )
        return 0

    if tool == "copilot":
        print(
            json.dumps(
                {
                    "permissionDecision": "deny",
                    "permissionDecisionReason": msg,
                }
            )
        )
        return 0

    if tool == "gemini":
        print(json.dumps({"decision": "deny", "reason": msg}))
        print(msg, file=sys.stderr)
        return 2

    # Claude Code, OpenAI Codex, Windsurf all hard-block on exit code 2 + stderr reason
    print(msg, file=sys.stderr)
    return 2


def emit_allow(tool: str) -> int:
    if tool == "cursor":
        print(json.dumps({"permission": "allow"}))
    elif tool == "copilot":
        print(json.dumps({"permissionDecision": "allow"}))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tool",
        choices=("auto", "claude", "cursor", "codex", "gemini", "windsurf", "copilot"),
        default="auto",
        help="Target hook wire protocol (default: auto-detect from stdin JSON)",
    )
    args = parser.parse_args()

    raw_stdin = sys.stdin.read()
    if not raw_stdin.strip():
        return 0

    try:
        payload = json.loads(raw_stdin)
    except ValueError:
        err = "[senior-dev-kit:INVALID_HOOK_JSON] Failed to parse hook stdin payload; failing closed."
        if args.tool == "cursor":
            print(json.dumps({"permission": "deny", "userMessage": err, "agentMessage": err}))
            return 0
        if args.tool == "copilot":
            print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": err}))
            return 0
        print(err, file=sys.stderr)
        return 2

    if not isinstance(payload, dict):
        print("[senior-dev-kit:INVALID_HOOK_PAYLOAD] Expected JSON object payload.", file=sys.stderr)
        return 2

    resolved_tool, command = detect_tool_and_command(payload, args.tool)
    if not command:
        return emit_allow(resolved_tool)

    violation = analyze_command(command)
    if violation:
        return emit_denial(resolved_tool, violation, command)

    return emit_allow(resolved_tool)


if __name__ == "__main__":
    raise SystemExit(main())
