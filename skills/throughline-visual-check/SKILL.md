---
name: throughline-visual-check
description: Throughline extension (hook, after-verify, optional, web and mobile). Screenshot the built screens in every state at the design widths and compare them with the approved ui-design prototypes and design tokens - layout, hierarchy, colours, type, spacing, states - with a pixel diff when the project has a visual-regression tool and a side-by-side review otherwise. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "visual check", "visual regression", "compare with the design", "cek tampilan", "sesuai desain", "bandingkan dengan prototipe".
---

# Visual check

**Iron law: every screen and state in the approved prototype is compared with a screenshot of the built app taken in this session; no "matches the design" without both images.**

## Interface

- Reads: SPEC.md `## Ext: ui-design` (approved prototypes, states), `docs/design/DESIGN.md` and tokens, the built app, a visual-regression setup if the project has one (`toHaveScreenshot`, Chromatic, Percy, Loki).
- Writes: screenshots in `docs/throughline/<slug>/evidence/visual/` (prototype and build side by side), `## Ext: visual-check` in PLAN.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-verify`; mismatches go through `throughline-implement`; an intended change from the prototype needs the user's approval and a ui-design update.
- Options: `serve` (command that starts the built app), `url`, `widths` (default: ui-design's widths, else `[390, 1280]`).

No approved ui-design for this feature → record `skipped: no prototype` and pass.

## 1. Capture

Start the built app. For each screen, each state, each width, take two screenshots with the same viewport: the prototype file and the built page in that state (seed data or URL params to reach empty, error, loading). Use the harness's browser tool or a short Playwright script run with `npx --yes playwright` outside the project's dependencies. No browser available → say so; optional hook → log and pass. Never install a browser, driver, or other tool outside the project yourself (for example into the home folder); give the user the command and let them run it.

A section that moves with scroll (pinned, scrubbed, revealed) is captured with motion on, at the same scroll positions in both: the start, middle and end of its scroll range. A static or reduced-motion mode is an extra state, never the only one: what scroll does (gaps at the end of a pin, overlapping sticky headings, backgrounds between sections) shows only while scrolling.

Name files `<screen>-<state>-<width>[-<scroll>]-proto.png` and `-build.png`. Stop the app when done.

## 2. Compare

- **With a visual-regression tool** in the project: run it; its diff and threshold decide.
- **Otherwise**: look at each pair and check, in this order: layout and alignment, hierarchy and type sizes, colours (tokens, not near-misses), spacing rhythm, content of every state, and nothing clipped or overflowing at the narrow width.

Also search the feature's diff for raw colour or size values (`#[0-9a-f]{3,8}`, `\d+px` in styles, Tailwind arbitrary values such as `bg-[#123]` or `p-[13px]`) that bypass DESIGN.md.

## 3. Record and gate

```markdown
## Ext: visual-check (<date>)
| Screen | State | Width | Result | Note |
|--------|-------|-------|--------|------|
| projects | empty | 390 | ✅ | |
| projects | list | 1280 | ❌ | card gap 24px vs space.8 (32px); title uses #222 not color.fg |
Raw values outside tokens: src/components/Card.svelte:14 (#222)
Evidence: docs/throughline/<slug>/evidence/visual/
```

Pass when every pair matches and no raw values bypass the tokens. Fail with each mismatch and its file. A difference the user prefers over the prototype → they approve it in chat, the prototype or DESIGN.md is updated, and the change is logged with their name.

## Red flags

Comparing against memory of the design · checking one state or one width · comparing scroll-driven sections only with motion off · "close enough" on token colours · updating the prototype to match a bug · a pixel-diff threshold raised to pass.
