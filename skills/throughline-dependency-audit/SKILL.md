---
name: throughline-dependency-audit
description: Throughline extension (hook, after-verify, usually required). Audit the branch's dependencies with the stack's own tool (npm/pnpm/yarn audit, cargo audit, pip-audit, govulncheck, or osv-scanner), fail on open Critical or High vulnerabilities reachable in production, and check the licences of every dependency the branch adds. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "dependency audit", "npm audit", "cargo audit", "CVE", "vulnerable packages", "cek dependency", "audit paket", "lisensi dependency".
---

# Dependency audit

**Iron law: no gate pass with an open Critical or High advisory in a production dependency, and every verdict comes from audit output run in this session.**

## Interface

- Reads: manifests and lockfiles on the branch and on the default branch, ADRs for dependencies the branch adds, `extensions.dependency-audit.options`.
- Writes: `## Ext: dependency-audit` in PLAN.md (advisories, licences, verdict).
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; on failure its gate fails, and upgrades go through `throughline-implement` (a major upgrade or a replacement package is an ADR trigger).
- Options: `fail_on` (default `high`: Critical and High), `licenses.deny` (default `[AGPL-3.0, GPL-3.0, SSPL-1.0]` for closed-source projects; empty for open source), `ignore` (advisory ids with the user's reason and an expiry date).

## 1. Run the audit

Pick the tool from the lockfile; do not add a dependency to run it.

| Lockfile | Command |
|----------|---------|
| `package-lock.json` | `npm audit --json` (`--omit=dev` for the production view) |
| `pnpm-lock.yaml` | `pnpm audit --json` |
| `yarn.lock` | `yarn npm audit --json` (Berry) or `yarn audit --json` |
| `Cargo.lock` | `cargo audit --json` (needs `cargo install cargo-audit`; ask first) |
| `requirements*.txt`, `uv.lock`, `poetry.lock` | `pip-audit` |
| `go.sum` | `govulncheck ./...` |
| any, as fallback | `osv-scanner --lockfile <file>` |

The tool is missing or has no network → say so. Required hook → fail with the install command for the user; optional → log one line and pass.

Done when you have the tool's output for every lockfile in the repo.

## 2. Triage each advisory

For each Critical and High: is the package in production or only in dev/build? Is it new on this branch or already on the default branch? Is there a fixed version within the allowed range?

- **Fixable** → the fix is an upgrade task (`npm audit fix` without `--force`, or a targeted bump), tested like any change.
- **Already on the default branch** → still listed; it blocks only when `fail_on` says so for existing advisories (default: it blocks, because shipping keeps it live). The user may defer it with a reason and date, written to `options.ignore` only after they say so.
- **No fix available** → show the advisory and the options (replace, mitigate, accept until a date); the user decides.

## 3. Licences of added dependencies

Diff the lockfile against the default branch. For each added package, read its licence from the lockfile or registry metadata. A licence in `licenses.deny`, or none declared → finding.

## 4. Record and gate

```markdown
## Ext: dependency-audit (<date>)
Tool: npm audit --omit=dev → 0 critical, 1 high, 3 moderate
| Package | Severity | Advisory | Prod? | New here? | Fix | Status |
|---------|----------|----------|-------|-----------|-----|--------|
| xml2js 0.4.23 | High | GHSA-… | yes | no | 0.5.0 | open |
Licences of 2 added packages: MIT, Apache-2.0 → ok
```

Pass when no open advisory at or above `fail_on` in production and no denied licence. Otherwise fail with the list and the fix for each.

## Red flags

`npm audit fix --force` · "it's only transitive" without checking reachability · ignoring an advisory without the user's reason and date · adding an audit tool to the project's dependencies without an ADR · a verdict from memory of the package's reputation.
