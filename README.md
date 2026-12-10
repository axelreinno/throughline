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
20 extensions ship with it (security audit, UI design, API contract, e2e, a11y, ...), each at a fixed hook point. Turn on the ones you need, or write your own, without touching the core.

</td>
<td width="50%" valign="top">

### 🧵 One thread, any agent
The same skills run in Claude Code, Codex, Cursor, OpenCode, and Gemini CLI, so the thread holds even when the agent changes.

</td>
</tr>
</table>

## 🚀 Quick start

### 1. Install

**Claude Code** (recommended: a plugin, hooks included)

```
/plugin marketplace add axelreinno/throughline
/plugin install throughline@throughline
```

The plugin adds two hooks, both need `python3`:
- **SessionStart** puts the router and the state of work in progress into every session, so the agent follows the workflow without being asked.
- **PreToolUse** is guardrail layer C.

**Other agents** (skill folders only, no hooks)

```bash
git clone https://github.com/axelreinno/throughline && cd throughline
bash scripts/install.sh                  # ~/.claude, ~/.agents (Codex, OpenCode, Cursor...), ~/.gemini
bash scripts/install.sh agents           # just one target: claude | agents | gemini
PROJECT=1 bash scripts/install.sh        # into the current repo instead of ~
LINK=1 bash scripts/install.sh           # symlink, stays in sync with your clone
```

> [!NOTE]
> These agents have no SessionStart hook; the `AGENTS.md` block written by `init-project.sh` (step 2) is what sends them to the router. Gemini CLI reads `GEMINI.md` by default: point it at `AGENTS.md` with `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` in `.gemini/settings.json`.

### 2. Set up a project

> [!IMPORTANT]
> Run this once per repository **and once per teammate** (git does not share `core.hooksPath`).

```bash
bash ~/.claude/skills/throughline-workflow/scripts/init-project.sh
# or from a clone: bash <throughline>/skills/throughline-workflow/scripts/init-project.sh
```

It creates `.throughline/git-hooks/` (commit it), sets `core.hooksPath`, creates `docs/adr/`, and adds a short throughline block to `AGENTS.md`. The router offers to run it if the hooks are missing. Run it again after updating throughline to pick up new hooks.

### 3. Ask for something

Describe a feature, report a bug, or say "I have an idea". On first use the agent writes `.throughline/config.yml` (see Configuration below), then the router picks the entry point and size.

## 🧭 How it works

### The stages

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

### What lands in your repo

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

Documents are committed on the feature branch with the code and merged in the same PR. Formats: [`ARTIFACTS.md`](skills/throughline-workflow/references/ARTIFACTS.md).

### Status and resuming

`Status:` moves through:

`brief-chosen` → `spec-approved` → `plan-approved` → `implementing` → `implemented` → `verified` → `reviewed` → `shipped`

[`status.py`](skills/throughline-workflow/scripts/status.py) reads `docs/throughline/` and prints, per feature, the next stage, every extension hook at a point already passed that left no `## Ext:` section, and every document that contradicts its `Status:`. Session start shows its output, and ship's pre-flight runs it with `--check`.

> [!TIP]
> To continue someone else's work: check out the branch and say "lanjutkan" / "continue"; the router reads `Status:` and `## Log`.

## 🧩 Extensions

Two kinds, registered under `extensions:` in the config:

- 🪝 **hook**: runs at a fixed point in a stage and writes a `## Ext: <name>` section. A `required: true` hook that fails, fails the gate.
- 🔀 **flow**: its own entry point, chosen by the router when a request matches its `when`.

All are opt-in except the two required by default (🔐 `security-audit`, 📦 `dependency-audit`). The router offers the ones that fit your stack when it creates the config.

| Point | Extension | What it does |
|-------|-----------|--------------|
| after-brainstorm | 🔎 `prior-art` | Existing products, open source and workarounds, every claim with a source |
| after-spec | 🎨 `ui-design` | `docs/design/DESIGN.md` in Google's design.md format (compiled to CSS variables or a Tailwind v4 theme) and a prototype per screen and state, approved before the plan |
| | 📜 `api-contract` | OpenAPI 3.1 contract (`docs/api/openapi.yaml`) approved before code; a changed operation needs a public-api ADR |
| | 🛡️ `threat-model` | STRIDE per entry point; High threats get testable mitigations as ACs |
| | 🪪 `privacy-review` | Personal-data inventory: purpose, basis, retention, deletion (UU PDP, GDPR) |
| after-plan | 🧭 `test-plan` | Scenarios per AC with level, data and the task that writes them |
| before-implement | 🧰 `env-setup` | Toolchain, install, `.env.example`, seed, and a green baseline |
| after-verify | 📦 `dependency-audit` | npm/cargo/pip audit + licences of added packages; open Critical/High fails |
| | ⚡ `perf-budget` | Lighthouse and bytes per page on a production build, median of 3 |
| | 🎭 `e2e` | Playwright / Maestro for the main flows, flaky counts as failing |
| | 🖼️ `visual-check` | Built screens vs approved prototypes, every state and width |
| | 🤝 `contract-test` | Running API validated against the OpenAPI contract, errors included |
| | 📈 `coverage-gate` | Coverage vs the default branch, and of new lines |
| after-review | 🔐 `security-audit` | 8 categories, every finding traced; open Critical/High fails the gate |
| | ♿ `a11y-audit` | axe scan + keyboard walk against WCAG 2.2 AA |
| | 📝 `docs-update` | README, API docs and `.env.example` follow the change |
| before-ship | 🗃️ `migration-dry-run` | Migration forward and back on a copy of realistic data |
| | 📰 `changelog` | Keep a Changelog entry in CHANGELOG.md and a semver suggestion |
| flow | 🧪 `spike` | Time-boxed experiment on a throwaway branch; the answer becomes a BRIEF or an ADR |
| | 🧯 `postmortem` | Blameless incident review in POSTMORTEM.md; follow-ups with owners enter the workflow |

```yaml
extensions:
  security-audit:
    type: hook
    skill: throughline-security-audit
    at: [after-review]
    required: true
  changelog:
    type: hook
    skill: throughline-changelog
    at: [before-ship]
    required: false
```

What each one needs, when to offer it, and how to write your own: [`EXTENSIONS.md`](skills/throughline-workflow/references/EXTENSIONS.md#extensions-that-ship-with-throughline). The test for core vs extension: does every project that reaches production need it? Planned extensions are in [ROADMAP.md](ROADMAP.md).

## 🛡️ Guardrails

| Layer | Where | What it stops |
|-------|-------|---------------|
| 📏 A: rules | `rules:` in config | Project rules checked by spec, plan, and review |
| 🪝 B: git hooks | `.throughline/git-hooks/` | Commits with secrets or `.env` files; commit messages that are not Conventional Commits; pushes to protected branches (except the first push that creates the default branch on an empty remote) or of branches off `git.branch`; pushes whose `guardrails.pre_push` checks (test, lint, typecheck...) fail. Works for every agent and every human |
| 🛑 C: agent hook | Claude Code `PreToolUse` | Force push, push to protected branches (asks for the first push to an empty remote), `--no-verify`, changing `core.hooksPath`, `rm -r` outside the repo, writing secret files; asks before deploy commands |

Turn a rule off per project by removing it from `guardrails.forbidden`.

## ⚙️ Configuration

`.throughline/config.yml` is written by the agent on first use: it detects your commands from manifests and CI and asks only for what it cannot detect. Every stage reads the same file. Full annotated template: [`config.yml`](skills/throughline-workflow/references/config.yml).

```yaml
version: 1
language: en                   # language of the documents; the agent talks to you in yours

stack:
  type: web                    # web | backend | mobile | ai-app
  framework: nextjs

commands:                      # "none" when a command does not exist
  test: pnpm test
  lint: pnpm lint
  typecheck: pnpm typecheck
  build: pnpm build
  evals: none

ship:
  default_branch: main
  pr: gh                       # gh | glab | none
  deploy: "auto on merge via Vercel"
  smoke: "curl -fsS https://example.com/health"
  rollback: "vercel rollback"
  merge: squash                # squash | merge | rebase
  auto_merge: false

git:
  branch: "^(feat|fix|hotfix|chore|refactor|docs)/[a-z0-9._-]+$"
  commits: conventional        # conventional | none
  update: merge                # merge | rebase

review:
  nits: report                 # report | fix | ignore
  max_diff_lines: 400

approval: chat                 # chat | pr  (pr: spec, plan and ADRs approved in a PR)

adr:
  dir: docs/adr
  triggers: [dependency, datastore, breaking-migration, public-api, auth, infra, llm-provider]

rules:                         # guardrail layer A, checked in spec, plan and review
  - "Every new endpoint has a resource-level authz check"

guardrails:
  protected_branches: [main]
  forbidden: [force-push, push-protected, edit-env, skip-hooks]
  pre_push: [test, lint, typecheck]

extensions:
  security-audit:
    type: hook
    skill: throughline-security-audit
    at: [after-review]
    required: true
  dependency-audit:
    type: hook
    skill: throughline-dependency-audit
    at: [after-verify]
    required: true
```

## 🧪 Try it

[`examples/sample-app`](examples/sample-app) is a zero-dependency invoice API (Node ≥ 22.18) with a planted bug that its tests do not catch.

> [!TIP]
> Open it with your agent and report: *"Total invoice inv-1 shows Rp1.942.500, but 2 × Rp1.500.000 + Rp250.000 + 11% VAT = Rp3.607.500"*, then watch `throughline-bugfix` reproduce it as a failing test before fixing it. `reset.sh` puts the bug back.

## 👩‍💻 Development

See [AGENTS.md](AGENTS.md) for the skill contract and editing conventions.

```bash
bash scripts/check-skills.sh            # frontmatter, required sections, line limit
python3 tests/test-pre-tool-use.py      # guardrail layer C
python3 tests/test-session-start.py     # router + project language at session start
python3 tests/test-extensions.py        # extension catalog, skill links, tokens-to-css
python3 tests/test-status.py            # status.py: next stage, missed hooks, contradictions
python3 tests/run-trials.py --validate  # trial case files parse (no cost)
bash tests/test-git-hooks.sh            # guardrail layer B
bash tests/test-adr-check.sh            # ADR trigger detection
claude plugin validate . --strict       # after editing .claude-plugin/ or hooks/
```

Behaviour regression: `python3 tests/run-trials.py` replays every case in [`tests/trials/cases/`](tests/trials/cases) with headless Claude Code and checks the files each turn produces. It uses model quota (a few dollars of API usage per case), so run it before a tag, not on every change.
