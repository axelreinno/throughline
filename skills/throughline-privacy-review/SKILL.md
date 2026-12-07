---
name: throughline-privacy-review
description: Throughline extension (hook, after-spec, optional). For features that collect, store, show or send personal data, inventory each field - purpose, legal basis, retention, who can see it, where it goes, how it is deleted or exported - against data minimisation and laws such as Indonesia's UU PDP and the GDPR, and turn gaps into ACs before code. Not legal advice. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "privacy review", "PII", "GDPR", "UU PDP", "data pribadi", "privasi".
---

# Privacy review

**Iron law: no personal field enters the design without a purpose, a retention period and a way to delete it; legal questions go to the user, never answered as fact.**

## Interface

- Reads: SPEC.md (data the feature handles), existing schema and models, logs and analytics calls near the change, third-party services named in ADRs, `docs/privacy*` or a privacy policy if the repo has one.
- Writes: `## Ext: privacy-review` in SPEC.md; new `AC-n` only after the user approves them.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-spec`, which hands off to `throughline-write-plan`.
- Options (`extensions.privacy-review.options`): `laws` (default `[uu-pdp, gdpr]`), `retention_default` (none: ask).

## 1. Decide whether it applies

Personal data is anything that identifies a person directly or combined: name, email, phone, address, ID numbers, photos, location, IP and device ids, payment data, health, children's data. The feature touches none → record `skipped: no personal data` and pass.

## 2. Inventory

```markdown
## Ext: privacy-review (<date>)
| Field | Sensitive? | Purpose (AC) | Basis | Stored where | Retention | Who sees it | Sent to | Delete / export |
|-------|------------|--------------|-------|--------------|-----------|-------------|---------|-----------------|
| customer phone | no | send order status (AC-3) | contract | orders table | 12 months after last order | shop staff | WhatsApp API | delete with customer |
```

Sensitive (specific) data under UU PDP and GDPR includes health, biometrics, genetic data, criminal records, children's data, and personal financial data: mark it and expect stricter handling.

Done when every field the feature reads, stores, logs, or sends has a row; unknown cells say `ask`.

## 3. Check

- **Minimisation**: is each field needed for an AC? Drop or coarsen the rest (birth year instead of birth date).
- **Exposure**: not in logs, URLs, error messages, analytics events, or client bundles; masked in lists.
- **Transfers**: each third party is in an ADR; data leaving the country is noted for the user.
- **Rights**: a person can see, correct, export, and delete their data; deletion reaches backups and third parties or the gap is stated.
- **Retention**: a period per field and how it is enforced (job, TTL, manual).

## 4. Gate

Show the inventory, the gaps, and the ACs that would close them (e.g. "AC-8: phone numbers are masked in the order list"). Ask the user to approve the ACs and to answer every `ask` cell (basis and retention are business and legal decisions), then end your turn. Say once that this is a checklist, not legal advice, and that a lawyer or DPO should review high-risk processing.

Approved ACs go into SPEC.md with a `DEC-n` row naming the user. An open `ask` on a sensitive field → the hook fails until answered.

## Red flags

Deciding the legal basis yourself · "we might need it later" as a purpose · personal data in logs or test fixtures · a third-party transfer without an ADR · calling the review legal advice.
