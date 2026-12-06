# AGENTS.md

## Using throughline from an agent without skill support

For any feature, bugfix, or change that touches code, read `skills/throughline-workflow/SKILL.md` first and follow it. It routes to one stage skill at a time (`throughline-write-spec`, `throughline-write-plan`, `throughline-implement`, `throughline-verify`, `throughline-review`, `throughline-ship`, plus `throughline-debug`). Load each `skills/<name>/SKILL.md` and the files it links in `references/` only when that stage starts.

## Lego contract (every skill must keep this)

1. **Standalone**: a skill works when it is the only one installed. Its iron law and core rules live inside its own SKILL.md, never only in the router.
2. **Files are the studs**: skills connect only through `docs/throughline/<slug>/SPEC.md` and `PLAN.md`, their `Status:` line (`draft → spec-approved → plan-approved → implementing → implemented → verified → reviewed → shipped`) and the `## Verify` / `## Review` / `## Ship` sections.
3. **Graceful input**: when the expected input file is missing, the skill builds a minimal one inline (e.g. criteria from the request) instead of failing or demanding another skill.
4. **Soft hand-off**: name the next skill as "`X` if installed; otherwise …". Never require another skill.
5. **Fixed header**: every SKILL.md has `Iron law`, `Interface` (Reads / Writes / Sets / Next), numbered steps ending on Done-when or Gate, and `Red flags`.

## Conventions for editing these skills

- Frontmatter: only `name` (matches folder, lowercase-hyphen, ≤ 64 chars) and `description` (≤ 1024 chars, includes trigger phrases, English + Indonesian).
- `SKILL.md` stays short and procedural: numbered steps, each ending on a "Done when" or a "Gate". Templates and question banks go in `references/`.
- Harness-neutral wording: say "the harness's question tool" or "subagent when supported", not one agent's tool names.
- One meaning in one file. Stage hand-offs go through `docs/throughline/<slug>/SPEC.md` and `PLAN.md` and their `Status:` line.
- After editing manifests: `claude plugin validate . --strict`. After editing the installer: `bash -n scripts/install.sh`.
