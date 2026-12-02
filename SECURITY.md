# Security policy

DashIt renders static HTML and runs an optional localhost-only server
(`dashit.py serve`, bound to 127.0.0.1). Commands for the live mode live in
each project's `actions.json` — the trust boundary — and are executed as
argv lists without a shell.

## Reporting a vulnerability

Please report privately via [GitHub Security Advisories](../../security/advisories)
rather than opening a public issue.
