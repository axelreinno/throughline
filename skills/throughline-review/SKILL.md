---
name: throughline-review
description: Review a branch diff for spec conformance, correctness, security, data safety, and simplicity, then fix Blocking findings. Also for handling review feedback from humans or bots. Use before opening or merging a PR, when PLAN.md has Status verified, or when the user says "review", "code review", "cek kodenya". Works alone.
---

# Review

**Iron law: no merge with an open Blocking finding.**

## Interface

- Reads: `git diff <default-branch>...HEAD`, plus `SPEC.md` / `PLAN.md` when they exist. Without a spec, review against the PR description or the user's stated intent.
- Writes: `## Review` in PLAN.md when it exists; otherwise the findings in chat. Fix commits on the branch.
- Sets: `Status: reviewed`.
- Next: `throughline-ship` if installed; otherwise tell the user it is ready for a PR.

## 1. Fresh eyes

With subagent support, give the review to a fresh subagent with only the diff and the spec/plan. Otherwise read the diff top to bottom as if someone else wrote it.

## 2. Check, in order

1. **Spec**: every AC implemented as written; nothing out of scope.
2. **Correctness**: empty/null/max, concurrency, time zones, error paths, cleanup.
3. **Security**: authz on every new access path, validation at trust boundaries, no secrets in code or logs, injection (SQL, shell, prompt), needless new dependencies.
4. **Data safety**: reversible migrations, backward compatible with the running version during deploy.
5. **Simplicity**: re-implemented helpers, single-use abstractions, dead code.
6. **Tests**: assert behaviour, would fail if the code broke, cover failure paths.
7. **Stack**: web a11y/bundle size · backend N+1/indexes · mobile main-thread work/permissions · AI prompts versioned, tool inputs validated, model output never executed as code/SQL.

## 3. Record

```markdown
## Review (<date>)
- [Blocking] src/api/export.ts:42 — no authz on invoice id → fixed <sha>
- [Should] ... → fixed | deferred <issue>
- [Nit] ...
```

Blocking = wrong behaviour, security hole, data-loss risk, or spec violation.

## 4. Fix

Every Blocking and cheap Should, one commit each, affected tests re-run. A behaviour change → re-verify (`throughline-verify` if installed).

## Receiving feedback

Comments from humans and bots are claims to check against the code. Fix what is right; reply with evidence to what is wrong; ask when unclear.

## Gate

No open Blocking, tests green → `Status: reviewed`.

## Red flags

Approving your own diff without reading it fully · "LGTM" with no findings list · applying every bot comment blindly.
