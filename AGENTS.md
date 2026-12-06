# AGENTS.md

## Using throughline from an agent without skill support

For any feature, bugfix, or change that touches code, read `skills/throughline-workflow/SKILL.md` first and follow it. It routes to one stage skill at a time (`throughline-write-spec`, `throughline-write-plan`, `throughline-implement`, `throughline-verify`, `throughline-review`, `throughline-ship`, plus `throughline-debug`). Load each `skills/<name>/SKILL.md` and the files it links in `references/` only when that stage starts.

## Workflow contract (every skill must keep this)

1. **One workflow**: `throughline-workflow` is loaded first; each stage ends on a gate and hands off by loading the next skill.
2. **State lives in files**: `docs/throughline/<slug>/SPEC.md` and `PLAN.md`, their `Status:` line (`spec-approved → plan-approved → implementing → implemented → verified → reviewed → shipped`) and the `## Verify` / `## Review` / `## Ship` sections.
3. **Missing input stops the stage**: route back to the stage that produces it; never improvise a substitute.
4. **Fixed shape**: every SKILL.md has `Iron law`, `Interface` (Reads / Writes / Sets / Next), numbered steps ending on Done-when or Gate, and `Red flags`.

## Conventions for editing these skills

- Frontmatter: only `name` (matches folder, lowercase-hyphen, ≤ 64 chars) and `description` (≤ 1024 chars, includes trigger phrases, English + Indonesian).
- `SKILL.md` stays short and procedural: numbered steps, each ending on a "Done when" or a "Gate". Templates and question banks go in `references/`.
- Harness-neutral wording: say "the harness's question tool" or "subagent when supported", not one agent's tool names.
- One meaning in one file. Stage hand-offs go through `docs/throughline/<slug>/SPEC.md` and `PLAN.md` and their `Status:` line.
- After editing manifests: `claude plugin validate . --strict`. After editing the installer: `bash -n scripts/install.sh`.
