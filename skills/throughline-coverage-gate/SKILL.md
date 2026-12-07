---
name: throughline-coverage-gate
description: Throughline extension (hook, after-verify, optional). Measure test coverage on the branch and on the default branch with the project's own coverage tool, fail when total coverage drops beyond a tolerance or when new and changed lines are poorly covered, and point at the uncovered lines that matter. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "coverage", "test coverage", "code coverage", "cakupan tes", "coverage turun", "cek coverage".
---

# Coverage gate

**Iron law: both numbers, branch and baseline, come from the same command run in this session; coverage never drops without the user's recorded decision.**

## Interface

- Reads: `commands.coverage` (else detected), the default branch, the branch diff, `extensions.coverage-gate.options`.
- Writes: `## Ext: coverage-gate` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; missing tests go through `throughline-implement`.
- Options: `tolerance` (percentage points the total may drop; default `0.1`), `new_lines_min` (default `80`), `baseline` (a fixed number instead of measuring the default branch).

## 1. Find the command

`commands.coverage` set → use it. Otherwise detect: `vitest run --coverage`, `jest --coverage`, `c8 npm test`, `node --test --experimental-test-coverage`, `cargo llvm-cov --summary-only` (or `cargo tarpaulin`), `pytest --cov`, `go test -cover ./...`. Ask for the report format the tool writes (lcov, json-summary, cobertura). A tool that is not installed is a dependency: ADR, or the optional hook logs and passes.

## 2. Measure the branch

Run the command; read **line coverage** (total) and, from the lcov or JSON report, coverage of the lines added or changed in `git diff <default>...HEAD`.

## 3. Measure the baseline

`options.baseline` set → use it. Otherwise create a temporary worktree of the default branch, install, run the same command, read the total, and remove the worktree:

```bash
git worktree add <tmp>/base <default-branch> && (cd <tmp>/base && <install> && <coverage command>)
git worktree remove --force <tmp>/base
```

Done when you have both totals from the same tool and format.

## 4. Record and gate

```markdown
## Ext: coverage-gate (<date>)
Command: npx vitest run --coverage (v8, lcov)
Total lines: 82.4% (main 82.9%) → −0.5 pts, tolerance 0.1 → ❌
New and changed lines: 61% (37/61) → below 80 → ❌
Uncovered that matter: src/export.ts:40-52 (error branch of AC-2), src/csv.ts:18 (quote escaping)
```

Pass when the drop is within `tolerance` and new-line coverage is at least `new_lines_min`. Otherwise fail and name the uncovered lines worth a test (branches tied to ACs and error handling first, not getters). The user may accept a drop with a reason; log it with their name, only after they say so.

## Red flags

Comparing numbers from different tools or flags · excluding files to raise the number · tests that execute lines without asserting anything · counting generated code · leaving the baseline worktree behind.
