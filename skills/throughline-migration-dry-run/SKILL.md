---
name: throughline-migration-dry-run
description: Throughline extension (hook, before-ship, optional, apps with a database). Before shipping a schema or data migration, run it on a copy of realistic data - never production - measure duration and locks, check row counts and invariants before and after, run the rollback, and record it so the deploy has no surprises. Skips itself when the branch adds no migration. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "migration dry run", "test the migration", "uji migrasi", "migrasi database aman?", "coba migrasi dulu".
---

# Migration dry run

**Iron law: a migration ships only after it ran forward and back on a copy of realistic data in this session; production is never the test bed.**

## Interface

- Reads: migrations added on the branch (`migrations/`, `prisma/migrations/`, `db/migrate/`, `*.sql`, `sqlx`/`diesel`/`sea-orm` folders), the ADR for a breaking migration, `extensions.migration-dry-run.options`.
- Writes: `## Ext: migration-dry-run` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-ship`, which runs pre-flight; a failure stops shipping and the fix goes through `throughline-implement`.
- Options: `copy` (command that creates a disposable database from a realistic source: an anonymised dump, a staging snapshot, or a seed of production size), `migrate` and `rollback` (the project's commands), `url_env` (env var name that points the commands at the copy), `invariants` (SQL checks that must hold).

No migration on the branch → record `skipped: no migration` and pass.

## 1. Prepare the copy

Run `options.copy`. Without it, ask the user for a source; offer a local container or a copied SQLite file. Refuse a connection string whose host is production, and never read credentials from `.env` yourself: the user sets them in the environment. Personal data in the copy must be anonymised or come from a non-production source.

## 2. Measure before

Row counts of every table the migration touches, the `invariants` queries, and the current schema version.

## 3. Forward

Run `migrate` against the copy, timed. Watch for: a long lock on a big table (`ALTER TABLE` that rewrites, an index built without `CONCURRENTLY` on Postgres), a backfill done in one transaction, a `NOT NULL` column without a default. Record duration and any warnings.

## 4. Check after

Row counts and invariants again; differences must be exactly what the spec expects. Run the app's tests or a smoke query against the migrated copy when the project supports pointing tests at it.

## 5. Back

Run `rollback`, then counts and invariants again: they must match step 2. A migration that cannot be rolled back (data dropped) is allowed only with an ADR that says so and a backup step in `ship.rollback`.

## 6. Record and gate

```markdown
## Ext: migration-dry-run (<date>)
Copy: anonymised dump 2026-12-01 (1.2 M invoices) in local postgres:16
| Step | Duration | Result |
|------|----------|--------|
| forward 0007_add_discount | 41 s | ok; invoices 1,204,331 → 1,204,331; invariant total>=0 ok |
| rollback | 3 s | ok; schema and counts match before |
Lock risk: none (column with default, Postgres 11+ no rewrite)
```

Pass when forward, checks, and rollback all succeed and the duration fits the deploy window. Otherwise fail with the step and the output. Clean up the copy.

## Red flags

Pointing `migrate` at production or a shared staging database without the user · a dry run on an empty database · skipping rollback because "we never roll back" · real personal data in a local copy · a migration edited after it was dry-run without running it again.
