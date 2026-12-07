---
name: throughline-a11y-audit
description: Throughline extension (hook, after-review, optional, web and mobile). Audit the feature's screens for accessibility against WCAG 2.2 AA - automated axe scan of every state, a keyboard-only walk, focus visibility and order, names and labels, headings and landmarks, contrast, zoom and reduced motion - and fail on serious issues. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "accessibility", "a11y", "WCAG", "axe", "screen reader", "aksesibilitas", "ramah disabilitas", "cek a11y".
---

# Accessibility audit

**Iron law: no pass without both an automated scan and a keyboard walk of every new or changed screen in this session; automated tools alone find only part of the problems.**

## Interface

- Reads: the screens and states the feature touches (SPEC.md, `## Ext: ui-design`), `docs/design/DESIGN.md` colour pairs, the built app.
- Writes: `## Ext: a11y-audit` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-review`, which hands off to ship; fixes go through `throughline-implement` and the change is re-verified.
- Options: `serve`, `url`, `fail_on` (default `serious`: axe impacts serious and critical).

## 1. Automated scan

Start the built app. For each screen and state:

```bash
npx --yes @axe-core/cli "<url><page>" --tags wcag2a,wcag2aa,wcag21aa,wcag22aa --exit
```

Or the project's own axe integration (`@axe-core/playwright`, `vitest-axe`) when it has one. Mobile: the platform's accessibility scanner or the runner's checks. A static site with no server: serve it with `python3 -m http.server` and scan that URL.

Always try the scan; reading the markup is no substitute. Only a failed attempt counts as "no browser": quote its error, say the scan did not run, and for an optional hook log it and continue with step 2. The npx cache may hold the scanner and its driver package; a browser itself (Chrome, Chrome for Testing via `browser-driver-manager` or `playwright install`) is never installed by you, inside or outside the project: give the user the command and let them run it.

## 2. Keyboard and focus walk

With the harness's browser tool, or by reading the markup when no browser is available (say which):

- Every interactive element is reachable with Tab in reading order and works with Enter/Space; no keyboard trap; Escape closes dialogs and returns focus.
- Focus is always visible (not removed by `outline: none` without a replacement).
- Skip link or landmarks let a user jump to the main content.

## 3. Semantics and content

- Each control has an accessible name: label for inputs, text or `aria-label` for icon buttons; images have meaningful `alt` or `alt=""` when decorative.
- One `h1`, headings in order; lists are lists; buttons are buttons, links go somewhere.
- Errors are announced and tied to their field (`aria-describedby`), not shown by colour only.
- Text contrast meets AA (DESIGN.md pairs, plus any new combination); content works at 200% zoom and 320 px width; motion respects `prefers-reduced-motion`.
- `lang` is set to the page language.

## 4. Record and gate

```markdown
## Ext: a11y-audit (<date>)
axe 4.10 (wcag22aa): 0 critical, 1 serious, 2 moderate · keyboard walk: browser
| # | Screen / state | Issue | WCAG | Impact | Where |
|---|----------------|-------|------|--------|-------|
| 1 | projects / list | icon-only filter button has no name | 4.1.2 | serious | src/components/Filter.svelte:9 |
```

Pass when nothing at or above `fail_on` is open and the keyboard walk found no blocker (trap, unreachable control, invisible focus). Otherwise fail with each issue and its fix. Moderate and minor: fix now or ask the user; log their decision with their name.

## Red flags

An axe pass reported as "accessible" · `aria-*` added to silence the tool instead of using the right element · `tabindex` above 0 · placeholder used as the label · skipping states that only appear after an action.
