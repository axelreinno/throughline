# AGENTS.md

This repository is the source of the throughline skills. These notes are for agents and people editing them.
(Projects that use throughline get their own short AGENTS.md block from `scripts/init-project.sh`.)

## Using throughline from an agent without skill support

For any feature, bugfix, or change that touches code, read `skills/throughline-workflow/SKILL.md` first and follow it. It routes to one stage skill at a time (`throughline-brainstorm`, `throughline-write-spec`, `throughline-write-plan`, `throughline-implement`, `throughline-verify`, `throughline-review`, `throughline-ship`, `throughline-bugfix`, plus `throughline-debug`). Load each `skills/<name>/SKILL.md` and the files it links in `references/` only when that stage starts.

## Workflow contract (every skill must keep this)

1. **One workflow**: `throughline-workflow` is loaded first; each stage ends on a gate and hands off by loading the next skill.
2. **State lives in files**: `docs/throughline/<slug>/` (BRIEF.md, SPEC.md, PLAN.md), their `Status:` line (`brief-chosen → spec-approved → plan-approved → implementing → implemented → verified → reviewed → shipped`), the `## Log` / `## Verify` / `## Review` / `## Ship` sections, and ADRs in `docs/adr/`.
3. **Missing input stops the stage**: route back to the stage that produces it; never improvise a substitute.
4. **Fixed shape**: every SKILL.md has an `Iron law`, `## Interface` (Reads / Writes / Sets / Next / Hooks), numbered steps ending on Done-when or Gate, and `## Red flags`, in ≤ 150 lines.
5. **Extensions stay outside the core**: a skill that not every production project needs is an extension (`hook` or `flow`, see `skills/throughline-workflow/references/EXTENSIONS.md`), never a branch inside a core skill.

## Conventions for editing these skills

- Frontmatter: only `name` (matches folder, lowercase-hyphen, ≤ 64 chars) and `description` (≤ 1024 chars, includes trigger phrases, English + Indonesian).
- `SKILL.md` stays short and procedural. Templates, question banks and formats go in `references/`; scripts in `scripts/`. Anything the installer must carry lives inside a skill folder.
- Harness-neutral wording: say "the harness's question tool" or "subagent when supported", not one agent's tool names.
- One meaning in one file: link to `references/ARTIFACTS.md`, `config.yml`, `EXTENSIONS.md` instead of restating them.

## Checks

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
bash -n scripts/*.sh skills/*/scripts/*.sh   # after editing shell scripts
```

Before a tag, replay the trials as behaviour regression: `python3 tests/run-trials.py` runs every case in `tests/trials/cases/` with headless Claude Code (costs money, a few dollars a case). A fix found in a trial gets a case or an assertion there, so it stays proven.
