---
name: throughline-changelog
description: Throughline extension (hook, usually before-ship, usually optional). Write a user-facing CHANGELOG.md entry for the change from SPEC.md and PLAN.md in Keep a Changelog format, suggest the semver bump, and hand the entry to the PR body. Runs when registered under extensions in .throughline/config.yml, or when the user asks to "update the changelog", "tulis changelog", "release notes".
---

# Changelog

**Iron law: every entry describes a change a user can notice, taken from SPEC.md and the diff; nothing invented, nothing internal.**

## Interface

- Reads: SPEC.md (problem, ACs, `Size:`), PLAN.md (`## Log`, `## Ship`), ADRs with `Trigger: public-api` or `breaking-migration`, `git log <default-branch>..HEAD`, existing `CHANGELOG.md`.
- Writes: `CHANGELOG.md` (entry under `## [Unreleased]`); `## Ext: changelog` in PLAN.md with the entry and the suggested bump.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-ship`, which puts the entry in the PR body.

## 1. Classify the change

From SPEC.md and the diff, sort each user-visible change into one Keep a Changelog group: **Added**, **Changed**, **Deprecated**, **Removed**, **Fixed**, **Security**.

Skip what users cannot notice: refactors, test-only changes, internal tooling, docs under `docs/throughline/`.

Done when every AC that changes behaviour sits in exactly one group, or the change is internal and needs no entry.

## 2. Write the entry

- Create `CHANGELOG.md` with the Keep a Changelog header if it does not exist.
- Add bullets under `## [Unreleased]`, in the document language from the config. One bullet per change, in the user's words, not the commit message.
- Fixes name the symptom the user saw ("Invoice totals now include item quantity"). Security fixes stay general until the release is out.
- Link the PR or spec when the project does so already.

## 3. Suggest the bump

- A `public-api` or `breaking-migration` ADR, or anything under **Removed** → **major**.
- **Added** or **Deprecated** → **minor**.
- Only **Fixed**, **Changed**, or **Security** → **patch**.

Suggest it in `## Ext: changelog`; change version numbers in manifests only when the project already does that in its release PRs.

## 4. Gate

Pass when the entry is written (or no entry is needed, with the reason) and recorded in `## Ext: changelog`. As an optional hook, a failure here is logged and shipping continues.

## Red flags

Pasting commit subjects as entries · listing internal refactors · an entry that is not backed by an AC or the diff · revealing exploit details in a Security entry before release.
