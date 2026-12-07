<p align="center">
  <img src="assets/icon.svg" alt="Throughline" width="96">
</p>

<p align="center">
  <img alt="Version: 1.0.0-dev" src="https://img.shields.io/badge/version-1.0.0--dev-E5383B?style=flat-square">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2F80ED?style=flat-square"></a>
  <img alt="Claude Code ready" src="https://img.shields.io/badge/Claude%20Code-ready-2EA44F?style=flat-square&logo=claude&logoColor=white">
  <img alt="Codex ready" src="https://img.shields.io/badge/Codex-ready-2EA44F?style=flat-square">
  <img alt="Cursor ready" src="https://img.shields.io/badge/Cursor-ready-2EA44F?style=flat-square&logo=cursor&logoColor=white">
  <img alt="OpenCode ready" src="https://img.shields.io/badge/OpenCode-ready-2EA44F?style=flat-square&logo=opencode&logoColor=white">
  <img alt="Gemini CLI ready" src="https://img.shields.io/badge/Gemini%20CLI-ready-2EA44F?style=flat-square&logo=googlegemini&logoColor=white">
  <img alt="Hooks need Python 3" src="https://img.shields.io/badge/hooks-python3-3776AB?style=flat-square">
</p>

# Throughline

**One disciplined thread from idea to production.**

> A *throughline* is a storytelling term: the red thread that connects a story from beginning to end, so every scene feels like part of one story. Here the scenes are the stages (brainstorm, spec, plan, implement, verify, review, ship), and the thread is the state in your repo that carries each one into the next. The icon shows it: three scenes, one red thread through all of them.

Throughline is a set of agent skills that takes a coding agent from "I don't know what to build yet" to a merged, deployed, smoke-tested change, for web, backend/API, mobile, and AI apps. It is one strict workflow, not a toolbox: every stage ends on a gate, writes its state to files in the repo, and hands off to the next stage. Works with Claude Code (plugin with hooks), and with Codex, Cursor, OpenCode, and Gemini CLI through skill folders and `AGENTS.md`.

```mermaid
flowchart LR
  R([🧭 router]) -- idea is vague --> B[💡 brainstorm<br/>BRIEF.md]
  B --> S
  R --> S[📝 write-spec<br/>SPEC.md + ADR gate]
  S --> P[🗺️ write-plan<br/>PLAN.md + ADR gate]
  P --> I[🔨 implement<br/>TDD, commits, ADR stop]
  I --> V[✅ verify<br/>evidence]
  V --> RV[🔍 review<br/>findings]
  RV --> SH[🚀 ship<br/>PR → CI → merge<br/>→ deploy → smoke]
  R -- something broke --> BF[🐛 bugfix<br/>failing test → root cause → fix<br/>hotfix mode for production down]
  D[🩺 debug<br/>called from any stage<br/>when something fails]
  linkStyle default stroke:#E5383B,stroke-width:2px
```

## 🤔 Why

<table>
<tr>
<td width="50%" valign="top">

### 🚦 Gates, not vibes
Spec and plan are approved before code; "done" needs command output from the same session; merge and deploy need your confirmation.

</td>
<td width="50%" valign="top">

### 📁 State lives in files, not chat
`docs/throughline/<slug>/` holds BRIEF.md, SPEC.md, and PLAN.md with a `Status:` line. Decisions go into the documents (`DEC-n`, `## Log`) and ADRs, so a new session, another agent, or a teammate on the same branch picks up exactly where work stopped.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📜 ADR gate
New dependencies, datastores, breaking migrations, public API changes, auth, infra, and new LLM providers need an Architecture Decision Record before they land.

</td>
<td width="50%" valign="top">

### 🛡️ Guardrails in three layers
Project rules the agent checks, shared git hooks, and an agent hook that blocks force pushes, pushes to `main`, edits to secrets, and skipped hooks.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🧩 Extensible
Add your own stages at fixed hook points (security audit, changelog, ...) without touching the core.

</td>
<td width="50%" valign="top">

### 🧵 One thread, any agent
The same skills run in Claude Code, Codex, Cursor, OpenCode, and Gemini CLI, so the thread holds even when the agent changes.

</td>
</tr>
</table>

## 🧰 Skills

**The thread: one stage after another**

| | Skill | Stage | What it does | Writes |
|---|-------|-------|--------------|--------|
| 🧭 | `throughline-workflow` | router | Reads state and config, picks the entry point and size (Micro / Standard / Large), loads the next stage | — |
| 💡 | `throughline-brainstorm` | 0 | Turns a vague idea into 2–3 options and one chosen direction | BRIEF.md |
| 📝 | `throughline-write-spec` | 1 | Scans the repo, interviews you, writes acceptance criteria (`AC-n`) and decisions | SPEC.md, ADRs |
| 🗺️ | `throughline-write-plan` | 2 | Researches, then splits the spec into self-contained tasks with tests | PLAN.md |
| 🔨 | `throughline-implement` | 3 | One task at a time: failing test first, minimal code, commit; logs deviations | code, `## Log` |
| ✅ | `throughline-verify` | 4 | Runs test/lint/typecheck/build/evals fresh and maps evidence to every `AC-n` | `## Verify` |
| 🔍 | `throughline-review` | 5 | Reviews against the spec, drift, ADRs, rules, correctness, security | `## Review` |
| 🚀 | `throughline-ship` | 6 | Pre-flight, PR, CI, merge, deploy, smoke test, rollback plan | `## Ship` |

**When something breaks**

| | Skill | Stage | What it does | Writes |
|---|-------|-------|--------------|--------|
| 🐛 | `throughline-bugfix` | entry | Triage → (hotfix mitigation) → reproduce as a failing test → debug → fix | `fix-<slug>/` |
| 🩺 | `throughline-debug` | support | Root cause before fix: reproduce, isolate, hypothesise, prove | — |

**Extensions that ship with it**

| | Skill | Stage | What it does | Writes |
|---|-------|-------|--------------|--------|
| 🔐 | `throughline-security-audit` | after review | 8 categories, every finding traced; open Critical/High fails the gate | `## Ext: security-audit` |
| 📰 | `throughline-changelog` | before ship | Keep a Changelog entry and a semver suggestion | CHANGELOG.md |
| 🔎 | `throughline-prior-art` | after brainstorm | Existing products, open source and workarounds, every claim with a source | `## Ext` in BRIEF |
| 🎨 | `throughline-ui-design` | after spec | DESIGN.md in Google's design.md format (compiled to CSS variables or a Tailwind v4 theme) and a prototype per screen and state, approved before the plan | `docs/design/`, prototypes |
| 📜 | `throughline-api-contract` | after spec | OpenAPI 3.1 contract approved before code; a changed operation needs a public-api ADR | `docs/api/openapi.yaml` |
| 🛡️ | `throughline-threat-model` | after spec | STRIDE per entry point; High threats get testable mitigations as ACs | `## Ext` in SPEC |
| 🪪 | `throughline-privacy-review` | after spec | Personal-data inventory: purpose, basis, retention, deletion (UU PDP, GDPR) | `## Ext` in SPEC |
| 🧭 | `throughline-test-plan` | after plan | Scenarios per AC with level, data and the task that writes them | `## Ext` in PLAN |
| 🧰 | `throughline-env-setup` | before implement | Toolchain, install, `.env.example`, seed, and a green baseline | `## Ext` in PLAN |
| 📦 | `throughline-dependency-audit` | after verify | npm/cargo/pip audit + licences of added packages; open Critical/High fails | `## Ext` in PLAN |
| ⚡ | `throughline-perf-budget` | after verify | Lighthouse and bytes per page on a production build, median of 3 | `## Ext` in PLAN |
| 🎭 | `throughline-e2e` | after verify | Playwright / Maestro for the main flows, flaky counts as failing | `## Ext` in PLAN |
| 🖼️ | `throughline-visual-check` | after verify | Built screens vs approved prototypes, every state and width | screenshots |
| 🤝 | `throughline-contract-test` | after verify | Running API validated against the OpenAPI contract, errors included | `## Ext` in PLAN |
| 📈 | `throughline-coverage-gate` | after verify | Coverage vs the default branch, and of new lines | `## Ext` in PLAN |
| ♿ | `throughline-a11y-audit` | after review | axe scan + keyboard walk against WCAG 2.2 AA | `## Ext` in PLAN |
| 📝 | `throughline-docs-update` | after review | README, API docs and `.env.example` follow the change | docs commit |
| 🗃️ | `throughline-migration-dry-run` | before ship | Migration forward and back on a copy of realistic data | `## Ext` in PLAN |
| 🧪 | `throughline-spike` | flow | Time-boxed experiment on a throwaway branch; the answer becomes a BRIEF or an ADR | BRIEF / ADR |
| 🧯 | `throughline-postmortem` | flow | Blameless incident review; follow-ups with owners enter the workflow | POSTMORTEM.md |

All are opt-in except the two required by default (`security-audit`, `dependency-audit`). The router offers the ones that fit your stack when it creates the config.

## 📦 Install

### Claude Code (recommended: plugin, includes the hooks)

```
/plugin marketplace add axelreinno/throughline
/plugin install throughline@throughline
```

The plugin adds two hooks: **SessionStart** puts the router into every session, so the agent follows the workflow without being asked, and **PreToolUse** is guardrail layer C. Both need `python3`.

### Other agents (skill folders only, no hooks)

```bash
git clone https://github.com/axelreinno/throughline && cd throughline
bash scripts/install.sh                  # ~/.claude, ~/.agents (Codex, OpenCode, Cursor...), ~/.gemini
bash scripts/install.sh agents           # just one target: claude | agents | gemini
PROJECT=1 bash scripts/install.sh        # into the current repo instead of ~
LINK=1 bash scripts/install.sh           # symlink, stays in sync with your clone
```

> [!NOTE]
> These agents have no SessionStart hook; the `AGENTS.md` block written by `init-project.sh` (below) is what sends them to the router. Gemini CLI reads `GEMINI.md` by default: point it at `AGENTS.md` with `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` in `.gemini/settings.json`.

## 🛠️ Set up a project

> [!IMPORTANT]
> Run this once per repository **and once per teammate** (git does not share `core.hooksPath`).

```bash
bash ~/.claude/skills/throughline-workflow/scripts/init-project.sh
# or from a clone: bash <throughline>/skills/throughline-workflow/scripts/init-project.sh
```

It creates `.throughline/git-hooks/` (commit it), sets `core.hooksPath`, creates `docs/adr/`, and adds a short throughline block to `AGENTS.md`. The router offers to run it if it sees the hooks are missing. Run it again after updating throughline to pick up new hooks.

`.throughline/config.yml` is written by the agent on first use: it detects your commands from manifests and CI and asks only for what it cannot detect. Every stage reads the same file. Full annotated template: [`skills/throughline-workflow/references/config.yml`](skills/throughline-workflow/references/config.yml).

```yaml
version: 1
language: en                     # language of the documents; the agent talks to you in yours
stack: { type: web, framework: nextjs }       # web | backend | mobile | ai-app
commands: { test: pnpm test, lint: pnpm lint, typecheck: pnpm typecheck, build: pnpm build, evals: none }
ship: { default_branch: main, pr: gh, deploy: "auto on merge via Vercel",
        smoke: "curl -fsS https://example.com/health", rollback: "vercel rollback", merge: squash, auto_merge: false }
git: { branch: "^(feat|fix|hotfix|chore|refactor|docs)/[a-z0-9._-]+$", commits: conventional, update: merge }
review: { nits: report, max_diff_lines: 400 }   # nits: report | fix | ignore
approval: chat                   # chat | pr  (pr: spec, plan and ADRs approved in a PR)
adr: { dir: docs/adr, triggers: [dependency, datastore, breaking-migration, public-api, auth, infra, llm-provider] }
rules:                           # guardrail layer A, checked in spec, plan and review
  - "Every new endpoint has a resource-level authz check"
guardrails: { protected_branches: [main], forbidden: [force-push, push-protected, edit-env, skip-hooks],
              pre_push: [test, lint, typecheck] }
extensions:
  security-audit:   { type: hook, skill: throughline-security-audit, at: [after-review], required: true }
  dependency-audit: { type: hook, skill: throughline-dependency-audit, at: [after-verify], required: true }
```

## 🗂️ What lands in your repo

```
.throughline/
  config.yml               project settings (commit)
  git-hooks/               shared pre-commit and pre-push (commit)
docs/throughline/<slug>/
  BRIEF.md                 chosen direction (when started from brainstorm)
  SPEC.md                  Status, Size, Owner, AC-n, DEC-n, A-n
  PLAN.md                  Tasks, Log, Verify, Review, Ship, Ext: <name>
docs/adr/NNNN-<title>.md   Architecture Decision Records
```

Status moves through:

`brief-chosen` → `spec-approved` → `plan-approved` → `implementing` → `implemented` → `verified` → `reviewed` → `shipped`

Documents are committed on the feature branch with the code and merged in the same PR. Formats: [`ARTIFACTS.md`](skills/throughline-workflow/references/ARTIFACTS.md).

> [!TIP]
> To continue someone else's work: check out the branch and say "lanjutkan" / "continue"; the router reads `Status:` and `## Log`.

## 🛡️ Guardrails

| Layer | Where | What it stops |
|-------|-------|---------------|
| 📏 A: rules | `rules:` in config | Project rules checked by spec, plan, and review |
| 🪝 B: git hooks | `.throughline/git-hooks/` | Commits with secrets or `.env` files; commit messages that are not Conventional Commits; pushes to protected branches or of branches off `git.branch`; pushes whose `guardrails.pre_push` checks (test, lint, typecheck...) fail. Works for every agent and every human |
| 🛑 C: agent hook | Claude Code `PreToolUse` | Force push, push to protected branches, `--no-verify`, changing `core.hooksPath`, `rm -r` outside the repo, writing secret files; asks before deploy commands |

Turn a rule off per project by removing it from `guardrails.forbidden`.

## 🧩 Extensions

Two kinds, registered under `extensions:` in the config:

- 🪝 **hook**: runs at a fixed point (`after-brainstorm`, `after-spec`, `after-plan`, `before-implement`, `after-verify`, `after-review`, `before-ship`, `after-ship`). A `required: true` hook that fails, fails the gate.
- 🔀 **flow**: its own entry point, chosen by the router when a request matches its `when`.

```yaml
extensions:
  security-audit: { type: hook, skill: throughline-security-audit, at: [after-review], required: true }
  changelog:      { type: hook, skill: throughline-changelog, at: [before-ship], required: false }
```

The full catalog with defaults and what each needs: [`EXTENSIONS.md`](skills/throughline-workflow/references/EXTENSIONS.md#extensions-that-ship-with-throughline), which is also how to write your own. The test for core vs extension: does every project that reaches production need it? Planned extensions are in [ROADMAP.md](ROADMAP.md).

## 🧪 Try it

[`examples/sample-app`](examples/sample-app) is a zero-dependency invoice API (Node ≥ 22.18) with a planted bug that its tests do not catch.

> [!TIP]
> Open it with your agent and report: *"Total invoice inv-1 shows Rp1.942.500, but 2 × Rp1.500.000 + Rp250.000 + 11% VAT = Rp3.607.500"*, then watch `throughline-bugfix` reproduce it as a failing test before fixing it. `reset.sh` puts the bug back.

## 👩‍💻 Development

See [AGENTS.md](AGENTS.md) for the skill contract and editing conventions.

```bash
bash scripts/check-skills.sh
python3 tests/test-pre-tool-use.py && python3 tests/test-session-start.py && bash tests/test-git-hooks.sh && bash tests/test-adr-check.sh
claude plugin validate . --strict
```
