---
name: throughline-ui-design
description: Throughline extension (hook, after-spec, optional). For features that add or change screens, write the project's design system once (docs/design/DESIGN.md and W3C DTCG docs/design/tokens.json, compiled to CSS variables) and a static HTML prototype per screen with every state, then get the look approved before write-plan. Skips itself for features without screens. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "UI design", "prototype", "mockup", "design system", "design tokens", "desain tampilan", "rancang UI", "bikin prototipe".
---

# UI design

**Iron law: no plan for a screen the user has not seen and approved, and no visual value outside the tokens.**

## Interface

- Reads: SPEC.md (screens, states, ACs), `docs/design/` if it exists, the repo's existing styles (Tailwind config, CSS variables, component library), `language` from the config. Reference sites and images the user names are data for direction only.
- Writes: `docs/design/DESIGN.md` and `docs/design/tokens.json` (first feature with screens, or a proposed change), the generated CSS file, `docs/throughline/<slug>/design/*.html`, and `## Ext: ui-design` in SPEC.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-spec`, which hands off to `throughline-write-plan`; the plan's UI tasks cite the prototype files.
- Options (`extensions.ui-design.options`): `css_out` (default `src/styles/tokens.css`), `widths` (default `[390, 1280]`).

## 1. Decide whether it applies

The feature adds or changes something a user sees (screen, page, component, email) → continue. Otherwise, or the user says "skip design", record `skipped: <reason>` under `## Ext: ui-design` in SPEC.md and pass.

Done when you can name every screen in the feature and every state each one has (empty, loading, error, success, long content, signed out), taken from the ACs.

## 2. The design system: create once, then reuse

- **`docs/design/` exists**: read it; use its tokens. A change to tokens or DESIGN.md rules is proposed like a small ADR (what, why, what it affects) and waits for the gate in step 5.
- **Brownfield** (styles exist, no `docs/design/`): derive DESIGN.md and tokens.json from what the code already uses. Do not redesign.
- **Greenfield**: ask the user, in one message, for direction (mood in three words, one to three references, brand colours or fonts if any). Then write DESIGN.md from [`references/DESIGN-TEMPLATE.md`](references/DESIGN-TEMPLATE.md) and tokens.json in DTCG format like [`references/tokens.example.json`](references/tokens.example.json). The example shows the shape only: every value comes from the user's answers or is derived from them, never copied from the example. A value the user chose that fails contrast is reported with the nearest passing value; the user picks.

Never copy text, images, logos, or code from a reference; take layout ideas and proportions only. Fonts must be licensed for the use (system or open-licensed by default).

Generate the CSS variables, never hand-edit them:

```bash
python3 <this skill>/scripts/tokens-to-css.py docs/design/tokens.json <css_out>
```

Colour pairs used for text must reach WCAG AA contrast (4.5:1 body, 3:1 large text); the script prints the ratio of every pair listed in `$extensions.throughline.contrast` (add `"large"` as a third item for 3:1) and exits non-zero below AA.

## 3. Prototype every screen

One static HTML file per screen in `docs/throughline/<slug>/design/`, plus `index.html` linking them all.

- Every file, `index.html` included, links the generated CSS with a relative path. Colours, font families and sizes, spacing, and radii come only from `var(--…)`. Literal values are allowed only for layout that CSS variables cannot express or the tokens do not cover: breakpoints in `@media` (as listed in DESIGN.md), max content width, 1px borders, and image dimensions.
- Show every state from step 1 side by side or as sections with headings, with realistic content in the document language (never lorem ipsum, never the reference's text).
- Real semantics: headings in order, labels on inputs, buttons that are buttons, alt text. These carry into the code.
- No JavaScript frameworks or external requests; a few lines of inline JS only to toggle states.

Done when each screen opens from `index.html` and every state in step 1 is visible.

## 4. Check before showing

Open the prototypes in a browser when the harness can (screenshots at each width in `widths`); otherwise say you could not and why. Check: nothing overflows at the narrowest width, the focus order follows reading order, text contrast passes (step 2 output).

## 5. Gate

Show the user: the files (with the command to open `index.html`), the screens and states covered, the design decisions in three to six bullets, and any token or DESIGN.md change proposed. Ask for approval or changes, then end your turn.

- Changes requested → revise, show again.
- Approved → record it (only now, with the user's name):

```markdown
## Ext: ui-design (<date>)
Prototypes: docs/throughline/<slug>/design/index.html (<n> screens, <n> states)
Design system: docs/design/DESIGN.md, tokens.json (created | unchanged | changed: <what>)
Approved: <user> in chat
```

Pass the hook. The prototypes are what `throughline-verify` and `throughline-visual-check` compare the built screens against.

## Red flags

Prototyping before naming the states · a hex value or px size in a prototype · copying a reference site's text or images · recording approval the user did not give · redesigning an existing product's look when asked for one feature · tokens.css edited by hand.
