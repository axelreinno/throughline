---
name: throughline-threat-model
description: Throughline extension (hook, after-spec, optional). Lightweight threat model for a feature that touches auth, user data, payments, file uploads, outside URLs or AI tools - assets, entry points, attackers, STRIDE threats, and mitigations that become ACs or plan constraints before any code. Skips itself for features without a trust boundary. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "threat model", "STRIDE", "attack surface", "model ancaman", "analisis risiko keamanan".
---

# Threat model

**Iron law: every threat rated High gets a mitigation that is testable, written into the spec or plan before code; nothing is accepted on the user's behalf.**

## Interface

- Reads: SPEC.md (ACs, data, roles), ADRs, existing auth and data-access code, `rules:` in the config.
- Writes: `## Ext: threat-model` in SPEC.md; new or changed `AC-n` only after the user approves them; accepted risks as `DEC-n` rows in SPEC.md `## Decisions and assumptions`, with the user's name.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-spec`, which hands off to `throughline-write-plan`; mitigations become tasks with tests, and `throughline-security-audit` later checks them in the code.

## 1. Decide whether it applies

The feature crosses a trust boundary: login or roles, other users' or tenants' data, money, uploads or downloads, fetched URLs, webhooks, secrets, or an AI model that can call tools or read private data. None of these → record `skipped: no trust boundary` and pass.

## 2. Map it

- **Assets**: what an attacker wants (invoice data, accounts, money, API keys, model budget).
- **Entry points**: every way in from the spec (routes, forms, uploads, webhooks, prompts).
- **Actors**: anonymous visitor, signed-in user of another tenant, malicious insider, compromised dependency, untrusted text reaching a model.

Done when each entry point names the assets it reaches and who can call it.

## 3. Find threats (STRIDE per entry point)

Spoofing · Tampering · Repudiation · Information disclosure · Denial of service · Elevation of privilege. For AI features add prompt injection and over-broad tool permissions. Only threats that can actually happen in this design; no generic lists.

Rate each: **High** (other users' data, money, account takeover, remote code) · **Medium** · **Low**.

## 4. Mitigate

Each High and Medium gets a mitigation that can be tested: a behaviour (new or changed AC, e.g. "AC-7: a user of another workspace gets 404 for /invoices/:id") or a constraint for the plan ("rate limit 10/min per user on export"). A mitigation that needs a new dependency or service is an ADR trigger.

```markdown
## Ext: threat-model (<date>)
| # | Entry point | Threat (STRIDE) | Rating | Mitigation | Becomes |
|---|-------------|-----------------|--------|------------|---------|
| 1 | GET /invoices/:id | I: invoice of another tenant | High | resource-level workspace check | AC-7 |
```

## 5. Gate

Show the table and the AC changes it proposes. Ask the user to approve the new ACs, and to fix or accept each remaining Medium or Low; then end your turn.

- Approved ACs are written into SPEC.md with a `DEC-n` row naming the user; the spec stays `spec-approved` because the user approved this change.
- An accepted risk becomes a `DEC-n` row with the user's name, only after they accept in chat.
- Any High without an approved mitigation → the hook fails; the spec goes back to `throughline-write-spec`.

## Red flags

A generic STRIDE checklist pasted without the design · a High "accepted" without the user · mitigations that cannot be tested · skipping because "we'll catch it in security-audit".
