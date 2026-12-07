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
Brief: <./BRIEF.md, or —>
Date: <YYYY-MM-DD>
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

## Language

Documents (BRIEF, SPEC, PLAN, ADR, fix docs, changelog entries) are written in `language` from the config, default `en`. That is a separate choice from the language you talk to the user in.

- **Translate**: titles, prose, AC and decision text, task descriptions, `## Log` lines, findings, ADR context and consequences.
- **Keep in English**, because skills and scripts read them: header keys (`Status:`, `Owner:`, `Size:`...), their values (`spec-approved`, `Proposed`, `Standard`...), section headings (`## Problem`, `## Log`, `## Verify`...), table headers (`Metric`, `Baseline`, `If wrong`, `Loading`, `Empty`...), source tags (`[user]`, `[code]`), IDs (`AC-1`, `DEC-2`, `T3`, `ADR-0001`).
- **Leave as is**: code, commands, paths, commit messages.

Example with `language: id`: `| AC-1 | Diberikan anggota workspace, ketika POST invoice valid, maka respons 201 | endpoint test |`.

## IDs

- `AC-n`: acceptance criterion in SPEC.md. Tasks, tests, and verify evidence cite it.
- `DEC-n`: a decision the user made (with the interview round). `A-n`: an assumption taken because nobody answered.
- `Tn`: task in PLAN.md. `ADR-NNNN`: decision record.

## Config

`.throughline/config.yml`, every key optional. Full annotated template: [`config.yml`](config.yml).
