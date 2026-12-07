---
name: throughline-env-setup
description: Throughline extension (hook, before-implement, optional). Before the first code change, make the working environment ready and proven - toolchain versions match the project, dependencies install, every env var the code reads is listed in .env.example, seed data exists, and the test command runs green as a baseline - so later failures are about the change, not the machine. Runs when registered under extensions in .throughline/config.yml, or when the user asks to "set up the environment", "setup env", "siapkan environment", "install dependencies", "project tidak bisa jalan".
---

# Environment setup

**Iron law: implementation starts only from a baseline you ran in this session: dependencies installed and the test command's real output recorded.**

## Interface

- Reads: manifests and lockfiles, version files (`.nvmrc`, `.node-version`, `.tool-versions`, `rust-toolchain.toml`, `engines`, `.python-version`), `commands:` in the config, `.env.example`, code that reads environment variables, seed or fixture scripts, PLAN.md.
- Writes: `.env.example` (names and safe placeholder values only), a seed script only when a task needs data and none exists, `## Ext: env-setup` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-implement` (or `throughline-bugfix`), which starts the first task.

Runs once per feature: if `## Ext: env-setup` already passed on this branch and the manifests have not changed since, say so and pass.

## 1. Toolchain

Compare installed versions (`node -v`, `cargo --version`, `python3 --version`…) with what the project pins. A mismatch → tell the user the exact version and the command their version manager uses; do not install system-wide tools yourself.

## 2. Dependencies

Install with the lockfile and the project's package manager (`npm ci`, `pnpm install --frozen-lockfile`, `cargo fetch`, `uv sync`…). A lockfile change caused only by installing is a red flag: stop and report it, do not commit it.

## 3. Environment variables

List every variable the code reads (`process.env.X`, `std::env::var("X")`, `os.environ[...]`, framework config). Each must be in `.env.example` with a placeholder and a one-line comment. Add missing names there. Never read, print, create, or edit `.env` or any file holding real secrets; if a real value is needed, ask the user to set it.

## 4. Data

If the tasks need data (a database, fixtures, a seed user), check that the seed or migration command exists and runs against a local or test database. Never point it at a shared or production database.

## 5. Baseline

Run `commands.test` (and `lint`, `typecheck`, `build` when set). Record the real result:

```markdown
## Ext: env-setup (<date>)
Toolchain: node 22.11 (pinned 22) ok · Deps: npm ci ok
Env: 4 vars, all in .env.example (added PAYMENT_WEBHOOK_SECRET)
Baseline: npm test → 41 passed, 0 failed · lint ok
```

## 6. Gate

- Baseline green → pass.
- Baseline already failing before any change → stop and show the failures. The user chooses: fix first (a separate bugfix or chore), or continue with the known failures listed in `## Log` with their name so verify does not blame the feature for them. End your turn.
- Missing toolchain or a secret only the user has → fail with the exact step the user must take.

## Red flags

Starting a task on an unproven baseline · committing a lockfile churned by install · real secrets in `.env.example` · reading `.env` "just to check" · seeding a shared database · upgrading a dependency to make setup pass (that is its own change, with an ADR if new).
