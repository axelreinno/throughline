---
name: throughline-perf-budget
description: Throughline extension (hook, after-verify, optional, web). Measure the built site against budgets in the config - Lighthouse performance score, Largest Contentful Paint, Cumulative Layout Shift, Total Blocking Time, and JavaScript/CSS bytes per page - on a production build, compare with the default branch, and fail when a budget is exceeded. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "performance budget", "Lighthouse", "Core Web Vitals", "bundle size", "cek performa", "website lambat", "ukuran bundle".
---

# Performance budget

**Iron law: numbers come from a production build measured in this session, run at least three times, and compared with a budget written down before the measurement.**

## Interface

- Reads: `commands.build`, the pages the feature adds or changes (SPEC.md, `## Ext: ui-design`), `extensions.perf-budget.options`.
- Writes: `## Ext: perf-budget` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; on failure its gate fails and the fix goes through `throughline-implement` (or `throughline-debug` to find the cause).
- Options: `serve` (command that serves the production build, e.g. `npm run preview`), `url` (default `http://localhost:4321`), `pages` (paths; default: those the feature touches), `budgets` (defaults below), `runs` (default 3).

Default `budgets`, mobile profile, per page: `{ performance: 90, lcp_s: 2.5, cls: 0.1, tbt_ms: 200, js_kb: 170, css_kb: 50 }` (score is a minimum, the rest maxima; bytes compressed). Keys left out keep their default.

## 1. Build and serve

Run `commands.build`, then `options.serve` in the background; wait until `url` answers. Never measure a dev server. Stop the server when done.

## 2. Measure

For each page, `runs` times:

```bash
npx --yes lighthouse "<url><page>" --only-categories=performance --output=json --output-path=<tmp>/lh-<page>-<n>.json --chrome-flags="--headless=new" --quiet
```

`npx --yes` runs the tool without adding it to the project. No Chrome or no network → say so; optional hook → log and pass. Never install a browser, driver, or other tool outside the project yourself (for example into the home folder); give the user the command and let them run it.

Take the **median** of each metric. Bytes per page: from the Lighthouse `resource-summary` (transfer size) or the build output.

Lighthouse measures the load only. A page with scroll-driven motion (pins, sticky parts, content that grows) also gets its layout shift measured while it is scrolled from top to bottom: a short Playwright script that sums `layout-shift` entries from a `PerformanceObserver` without `hadRecentInput`, reported as `CLS (scroll)` against the same `cls` budget.

## 3. Compare

Do the same on the default branch only when a page existed before (a temporary `git worktree`, removed afterwards), to show the change the feature made.

```markdown
## Ext: perf-budget (<date>)
Build: npm run build · serve: npm run preview · 3 runs, median, mobile
| Page | Perf | LCP | CLS | TBT | JS KB | CSS KB | vs main | Budget |
|------|------|-----|-----|-----|-------|--------|---------|--------|
| / | 96 | 1.8 s | 0.02 | 40 ms | 38 | 12 | JS +6 KB | ok |
| /projects | 84 | 3.1 s | 0.00 | 90 ms | 41 | 12 | new | **LCP, perf over** |
```

## 4. Gate

All pages within budget → pass. Over budget → fail, naming the page, the metric, and the likely cause from the report (largest image, render-blocking resource, unused JS). A budget changes only when the user says so; log the new value with their name.

## Red flags

Measuring `npm run dev` · one run · changing the budget to make it pass · comparing a desktop run with a mobile budget · leaving the preview server running.
