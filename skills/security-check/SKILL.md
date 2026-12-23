---
name: security-check
description: Audits code changes and trust boundaries for exploitable security flaws, secret exposure, auth gaps, and risky dependencies. Use whenever a diff touches authentication, authorization, external inputs, file/shell/DB sinks, secrets, crypto, or lockfiles.
---

# Security Check (`security-check`)

Trace untrusted data from entry points to sensitive sinks across changed code and verify access controls, secrets hygiene, and dependency changes.

## Steps

1. **Map trust boundaries touched by the diff**
   Inspect `git diff <base>...HEAD` (and working tree changes) to list every new or modified entry point (HTTP routes, webhooks, CLI args, file uploads, queues, LLM/tool inputs) and every sensitive sink (SQL/ORM raw queries, shell commands, filesystem paths, HTML/template rendering, outbound URLs, deserializers).

2. **Verify authentication and authorization (AuthN / AuthZ)**
   Confirm every protected route/action enforces both identity and object-level ownership (preventing IDOR / cross-tenant access). Check that deny-by-default applies when claims, roles, or session tokens are missing or malformed.

3. **Trace input validation and sink safety**
   Verify parameterized queries (no string-interpolated SQL), argument-array process spawning (no shell string concatenation), canonicalized path checks against traversal (`..`, symlinks), SSRF host/IP allowlisting on user-supplied URLs, and output encoding / CSRF protection on state-changing web endpoints.

4. **Scan for secret leakage and unsafe logging**
   Check added lines, fixtures, configs, and log/error statements for hardcoded keys, tokens, credentials, PII dumps, or overly verbose stack traces returned to external clients. Verify `.env*` and key files remain gitignored.

5. **Audit dependency and configuration changes**
   If manifest or lockfiles changed, verify package names (no typosquats), necessity, pinned versions, and run the ecosystem's local vulnerability check (`npm audit`, `pip-audit`, `cargo audit`, `govulncheck`) when available. Check CORS, cookie flags, TLS, and permissions for permissive defaults.

## Pitfalls

- **Checklist theater:** Emitting generic OWASP boilerplate unrelated to the changed code instead of tracing actual `source -> sink` paths with `file:line` proof.
- **Checking AuthN while missing AuthZ:** Confirming a user is logged in while failing to verify they own the `org_id` or `resource_id` in the request.
- **Echoing raw secrets in reports:** Copying an actual leaked token into the review summary instead of redacting it (`file:line` + key name only).
- **Ignoring test/script files:** Overlooking real credentials or `curl | bash` patterns committed inside helper scripts or test fixtures.

## Verification

- Every entry point, sensitive sink, and dependency diff in the change was traced and accounted for.
- Report findings classified as `Critical`, `High`, `Medium`, or `Low`, each with `file:line`, concrete exploit path (`entry -> sink`), and minimal remediation—or state `No exploitable findings in diff` with the list of surfaces checked.
- Confirm any available local secret/dependency scanner commands executed are reported with exact command and exit code.
