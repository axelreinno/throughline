---
name: throughline-e2e
description: Throughline extension (hook, after-verify, optional, web and mobile). Run the end-to-end suite (Playwright for web, Maestro for mobile, or the project's own runner) against the built app for the feature's main user flows, check that every flow marked e2e in the test plan has a passing test, and keep the traces of failures. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "e2e", "end-to-end test", "Playwright", "Maestro", "tes end-to-end", "uji alur utama".
---

# End-to-end

**Iron law: a main flow counts as covered only when its e2e test ran against a built app in this session and passed; a flaky pass is not a pass.**

## Interface

- Reads: `commands.e2e` (or the runner's config: `playwright.config.*`, `.maestro/`), PLAN.md `## Ext: test-plan` (scenarios marked e2e), SPEC.md ACs.
- Writes: `## Ext: e2e` in PLAN.md; trace and screenshot paths of failures.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; on failure its gate fails, and missing or broken tests go through `throughline-implement`.
- Options: `serve` (command that starts the built app, unless the runner starts it), `retries` (default 0).

## 1. Find the runner

`commands.e2e` set → use it. Otherwise detect Playwright (`@playwright/test` in the manifest) or Maestro (`.maestro/` flows). No runner in the project: adding one is a new dependency, so it needs an ADR and tasks in a plan. Never install a browser, driver, or other tool outside the project yourself (for example into the home folder); give the user the command and let them run it. Required hook → fail with that; optional → log one line and pass.

## 2. List the main flows

From `## Ext: test-plan` (scenarios with level `e2e`), or, without a test plan, from the ACs: the one or two paths a user takes to get the feature's value (sign in → export → file downloaded). Each flow maps to a test file and test name.

Done when every main flow has a test, or the missing ones are listed.

## 3. Run

Build, start the app (`options.serve` or the runner's `webServer`), then run the suite, the feature's tests first:

```bash
npx playwright test e2e/export.spec.ts --reporter=line --trace=retain-on-failure
maestro test .maestro/export.yaml
```

Run it a second time when anything failed or retried. A test that passes on one run and fails on another is **flaky**: report it as failing.

Stop every process you started.

## 4. Record and gate

```markdown
## Ext: e2e (<date>)
Runner: Playwright 1.49, chromium · app: npm run preview
| Flow | Scenario | Test | Result |
|------|----------|------|--------|
| admin exports invoices | S3 (AC-1) | e2e/export.spec.ts › exports this month | ✅ 2/2 runs |
Whole suite: 12 passed, 0 failed, 0 flaky
```

Pass when every main flow passed on every run and the rest of the suite is green. Fail on a missing test, a failure, or flakiness; include the trace path and the first failing step.

## Red flags

Running against the dev server when a build exists · raising `retries` to get green · `test.skip` or `.only` left in a test · a flow "covered" by a test that never asserts the outcome · tests that depend on production data.
