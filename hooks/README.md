# Destructive Command Guard (`hooks/`)

Deterministic pre-execution hook that intercepts catastrophic shell commands before an AI coding agent can run them.

Rules in `AGENTS.md` or `CLAUDE.md` are probabilistic prompt guidance—an agent under context pressure can still forget them. Hooks run outside the model as local code and block execution before the shell spawns.

---

## Supported Tools & Wire Protocols

Only tools with native pre-command execution hooks are included here. [`destructive-command-guard.py`](./destructive-command-guard.py) requires Python 3.9+ (standard library only, zero `pip` packages) and handles each tool's `stdin` / `stdout` / exit-code protocol:

| Tool | Hook Config Destination | Hook Event | Copy Script To |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `.claude/settings.json` ([snippet](./configs/claude-settings.json)) | `PreToolUse` (`matcher: "Bash"`) | `.claude/hooks/destructive-command-guard.py` |
| **Cursor (v1.7+)** | `.cursor/hooks.json` ([snippet](./configs/cursor-hooks.json)) | `beforeShellExecution` (`failClosed: true`) | `.cursor/hooks/destructive-command-guard.py` |
| **OpenAI Codex** | `.codex/hooks.json` ([snippet](./configs/codex-hooks.json)) + run `/hooks` once to trust | `PreToolUse` (`matcher: "Bash"`) | `.codex/hooks/destructive-command-guard.py` |
| **Gemini CLI (`v0.26+`)** | `.gemini/settings.json` ([snippet](./configs/gemini-settings.json)) | `BeforeTool` (`matcher: "run_shell_command"`) | `.gemini/hooks/destructive-command-guard.py` |
| **Windsurf (Cascade)** | `.windsurf/hooks.json` ([snippet](./configs/windsurf-hooks.json)) | `pre_run_command` (auto-detected) | `.windsurf/hooks/destructive-command-guard.py` (`chmod +x`) |
| **GitHub Copilot** | `.github/hooks/destructive-command-guard.json` ([snippet](./configs/copilot-hooks.json)) | `preToolUse` (`matcher: "bash"`) | `.github/hooks/destructive-command-guard.py` |

### Why There Is No Environment-Variable Bypass
The guard intentionally provides **no** `ALLOW_DESTRUCTIVE=1` or inline comment override. Because coding agents receive the hook's denial message in context, an agent could otherwise read the error and re-run the same command with the bypass variable prepended. When you genuinely want to run a blocked operation (such as `git reset --hard` or `terraform destroy`), run it directly in your own terminal.

---

## What It Blocks

- **Filesystem & Disk Destruction:** `rm -rf` on `/`, `~`, `$HOME`, `.`, `..`, `*`, `.git`, or system roots (`/etc`, `/usr`, `/Users`, `/home`, etc.); `rm --no-preserve-root`; broad `find ... -delete` / `-exec rm`; `mkfs*`, `wipefs`, `fdisk`, `parted`, `shred`, `diskutil erase*`, `dd of=/dev/*`; `chmod -R 777` and recursive `chmod`/`chown` on root/home paths.
- **Irreversible Git Operations:** `git reset --hard` / `--merge`; `git clean -f` / `-fd` / `-fdx`; `git checkout -- .` and `git checkout --force`; workspace-wide `git restore .`; `git push --force` / `-f` / `--force-with-lease` / `+branch` force refspecs; remote deletion of `main`/`master`/`production`; `git branch -D`; `--no-verify` (`-n`) hook bypasses on `commit` and `push`.
- **Database & Infrastructure Wipes:** Inline SQL `DROP DATABASE/SCHEMA/TABLE`, `TRUNCATE`, `FLUSHALL`/`FLUSHDB`, and `DELETE FROM <table>;` without a `WHERE` clause; `prisma migrate reset`, `prisma db push --force-reset`, `supabase db reset`, Rails `db:drop` / `db:reset`, Django `manage.py flush`; `terraform destroy`, `pulumi destroy`, `kubectl delete namespace` / `--all`, `helm uninstall`, `aws s3 rb --force`, `gcloud projects delete`, and `docker system/volume prune` with `--volumes` or `-a`.
- **Unreviewed Remote Execution & Wrappers:** `curl ... | bash` and `wget ... | sh` / `python3`; commands wrapped in `sudo`, `env`, compound `;` / `&&` / `||`, `$(...)` subshells, `xargs`, `eval`, or `bash -c "..."`.

Safe everyday commands—such as `rm -rf dist build`, `git restore --staged`, `git branch -d`, `git checkout -b`, `DELETE FROM ... WHERE ...`, and commit messages or `echo` strings *mentioning* blocked commands—are tokenized via `shlex` and allowed without false positives.

---

## What This Guard Does NOT Catch

Static command-string hooks prevent **accidental agent mistakes**, not adversarial prompt injection or arbitrary code execution. Specifically, this guard does **not** catch:

1. **Code inside general-purpose interpreters or scripts:** Commands such as `python3 -c "import shutil; shutil.rmtree('src')"`, `node -e "fs.rmSync(...)"`, or writing a destructive shell script to `./cleanup.sh` via a file-write tool and then running `./cleanup.sh`.
2. **Indirect build targets and aliases:** Destructive commands hidden behind `npm run db:nuke`, `make clean-all`, shell aliases, or custom wrapper binaries.
3. **Dynamic shell obfuscation:** Commands assembled at runtime via variable indirection (`CMD="rm -rf"; $CMD ~`), Base64/hex decoding without a direct `curl`/`wget` pipe, or glob expansions evaluated solely by the OS.
4. **Project-specific file or row loss:** `rm -rf src/payments` (scoped project subdirectories are allowed so `rm -rf dist` works) or `DELETE FROM users WHERE id >= 0` (syntactically contains a `WHERE` clause that matches every row).
5. **Non-shell tools and MCP servers:** File truncation through native `Write`/`Edit` tools, direct SQL mutations executed through a database MCP server, or cloud SDK calls.

**Defense-in-depth requirement:** Pair this hook with OS/container sandboxing, least-privilege local database/cloud credentials, Git branch protection rules on `main`, and regular commits or [`worktree`](../skills/worktree/SKILL.md) isolation.

---

## Running Tests

```bash
python3 hooks/test_guard.py
```
