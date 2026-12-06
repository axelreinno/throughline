# Throughline documents

## Layout

```
.throughline/config.yml
docs/adr/NNNN-<title>.md               # project-level decisions (or adr.dir)
docs/throughline/<slug>/BRIEF.md       # optional, from throughline-brainstorm
docs/throughline/<slug>/SPEC.md        # what and why: AC-n, DEC-n / A-n, Owner
docs/throughline/<slug>/PLAN.md        # how: tasks, Log, Verify, Review, Ship
```

`<slug>` is a short kebab-case name for the work, e.g. `invoice-export`.

## Status values

`brief-chosen → spec-approved → plan-approved → implementing → implemented → verified → reviewed → shipped`

The `Status:` line sits near the top of SPEC.md and PLAN.md. SPEC.md moves to `spec-approved` and later `shipped`; PLAN.md carries the rest.

## Header lines

SPEC.md:
```
Status: spec-approved
Owner: <name>
Size: Micro | Standard | Large
Stack: <type>, <framework>
ADR: <ADR-NNNN (status), or —>
```

PLAN.md:
```
Status: implementing
Spec: ./SPEC.md
Branch: feat/<slug>
```

## PLAN.md sections

```
## Tasks      - [ ] Tn: <behaviour> — AC-n, with Files, Context, Test
## Log        - <YYYY-MM-DD> Tn: <decision or deviation> · <who decided>
## Verify     filled by throughline-verify
## Review     filled by throughline-review
## Ship       filled by throughline-ship
```

`## Log` holds one line per decision or deviation: a changed approach, a split task, a skipped stage, an approval in a PR, a hotfix incident note. It is not a diary of steps taken.

## IDs

- `AC-n`: acceptance criterion in SPEC.md. Tasks, tests, and verify evidence cite it.
- `DEC-n`: a decision the user made (with the interview round). `A-n`: an assumption taken because nobody answered.
- `Tn`: task in PLAN.md. `ADR-NNNN`: decision record.

## Config

```yaml
version: 1
language: en            # language of SPEC/PLAN/ADR documents
stack: { type: web, framework: nextjs }
commands: { test: pnpm test, lint: pnpm lint, typecheck: pnpm typecheck, build: pnpm build, evals: none }
ship: { default_branch: main, pr: gh, deploy: "auto on merge via Vercel", smoke: "curl -fsS https://example.com/health", rollback: "vercel rollback", auto_merge: false }
approval: chat          # chat | pr
adr:
  dir: docs/adr
  triggers: [dependency, datastore, breaking-migration, public-api, auth, infra, llm-provider]
```
