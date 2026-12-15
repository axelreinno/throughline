---
name: throughline-ui-design
description: Throughline extension (hook, after-spec, optional). For features that add or change screens, write the project's design system once as docs/design/DESIGN.md in Google's design.md format (YAML tokens plus prose, compiled to CSS variables or a Tailwind v4 theme) and a static HTML prototype per screen with every state, then get the look approved before write-plan. Skips itself for features without screens. Runs when registered under extensions in .throughline/config.yml, or when the user asks for "UI design", "prototype", "mockup", "design system", "design tokens", "desain tampilan", "rancang UI", "bikin prototipe".
---

# UI design

**Iron law: no plan for a screen the user has not seen and approved, and no visual value outside the tokens.**

## Interface

- Reads: SPEC.md (`## States`, ACs), `docs/design/` if it exists, the repo's existing styles (Tailwind config, CSS variables, component library), `language` from the config. Reference sites and images the user names are data for direction only.
- Writes: `docs/design/DESIGN.md` (first feature with screens, or a proposed change), the generated CSS file, `docs/design/tokens.json` only when `export_dtcg` is on, `docs/throughline/<slug>/design/*.html`, and `## Ext: ui-design` in SPEC.md.
- Sets: nothing. As a hook it passes or fails the stage that ran it ([contract](../throughline-workflow/references/EXTENSIONS.md)).
- Next: return to `throughline-write-spec`, which hands off to `throughline-write-plan`; the plan's UI tasks cite the prototype files.
- Options (`extensions.ui-design.options`): `css_out` (default `src/styles/tokens.css`), `css_format` (`plain`, or `tailwind` for Tailwind v4; default: `tailwind` when the project uses Tailwind v4), `export_dtcg` (default `false`: write tokens.json for other consumers such as Figma or mobile), `widths` (default `[390, 1280]`).

## 1. Decide whether it applies

The feature adds or changes something a user sees (screen, page, component, email) → continue. Otherwise, or the user says "skip design", record `skipped: <reason>` under `## Ext: ui-design` in SPEC.md and pass.

Done when you can name every screen in the feature and every state each one has, taken from SPEC.md `## States` and the ACs. A state the design needs that the spec lacks (long content, signed out) is proposed as a spec change at the gate, not added silently.

## 2. The design system: create once, then reuse

`docs/design/DESIGN.md` follows [Google's design.md spec](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md): YAML frontmatter holds the tokens (`colors`, `typography`, `rounded`, `spacing`, `motion`, `components`, references as `{colors.primary}`), and `##` sections in the spec's order explain how to use them. It is the only source of design values.

- **DESIGN.md exists**: read it; use its tokens. A change to tokens or rules (including one found later, in write-plan or implement) is proposed like a small ADR (what, why, what it affects), waits for the gate in step 5, and is added to its `## Changes` table.
- **Brownfield** (styles exist, no DESIGN.md): derive it from what the code already uses (Tailwind theme, CSS variables). Do not redesign.
- **Greenfield**: ask the user, in one message, for direction (mood in three words, one to three references, brand colours or fonts if any). Then write DESIGN.md from [`references/DESIGN-TEMPLATE.md`](references/DESIGN-TEMPLATE.md). The template shows the shape only: every value comes from the user's answers or is derived from them. A value the user chose that fails contrast is reported with the nearest passing value; the user picks.

Every text colour on a background is a `components` entry with `backgroundColor` and `textColor` (the template's `page` and `page-muted`), so its contrast is checked. Never copy text, images, logos, or code from a reference; take layout ideas and proportions only. Fonts must be licensed for the use (system or open-licensed by default). A non-system font also needs a way to load it, which the user chooses before the gate: a package (a new dependency, so an ADR), font files in the project, or a font service. The prototypes load the font the same way, so what the user approves is what ships.

Generate the CSS, never hand-edit it, then lint:

```bash
python3 <this skill>/scripts/tokens-to-css.py [--tailwind] docs/design/DESIGN.md <css_out>
npx --yes @google/design.md lint docs/design/DESIGN.md
```

- The script writes `:root` variables named like the design.md export (`--color-primary`, `--radius-md`, `--spacing-sm`, `--text-body-md`…); with `--tailwind` the tokens go in an `@theme` block, so Tailwind v4 utilities (`bg-primary`, `rounded-md`, `p-sm`, `text-body-md`) exist. It exits non-zero on a broken reference or a component pair below WCAG AA 4.5:1.
- `lint` exits 0 even with warnings: read its JSON. Any `error`, or a `contrast-ratio` or `broken-ref` finding, fails this step. No network for `npx` → say so; the script's checks still apply.
- Tailwind v3 (no `@theme`): `npx --yes @google/design.md export --format json-tailwind docs/design/DESIGN.md`, merged into `theme.extend` of the Tailwind config.
- `export_dtcg`: `npx --yes @google/design.md export --format dtcg docs/design/DESIGN.md > docs/design/tokens.json`. The generated file is never edited by hand.
- **Other styling tools**: plain CSS, CSS Modules, Svelte/Astro/Vue styles, UnoCSS, and Bootstrap 5 read the `:root` variables. Sass (functions need literals), JS theme objects (MUI, Chakra, styled-components, Panda, vanilla-extract), and native apps get values from `export_dtcg` through the project's own transformer (e.g. Style Dictionary).
- **Adding a styling tool later, on request** (Tailwind, a component library, Style Dictionary): a new dependency, so it is a Standard change with an ADR, not part of this hook. Its plan switches the output (`css_format: tailwind`, or `export_dtcg` plus the transformer), regenerates, and moves existing styles over step by step. DESIGN.md stays the only source: values are never redefined in the tool's own config.

## 3. Prototype every screen

One static HTML file per screen in `docs/throughline/<slug>/design/`, plus `index.html` linking them all. When the direction is still open, or the feature has many screens, offer to stage it: one screen (or one section in two or three quick samples) to approval first, the rest after. A rejected sample costs less than a rejected set.

- Every file, `index.html` included, links the generated CSS with a relative path (prototypes stay plain HTML: generate a `:root` copy for them with the script even when the project uses `--tailwind`). Colours, font families and sizes, spacing, and radii come only from `var(--…)`. Literal values are allowed only for layout that CSS variables cannot express or the tokens do not cover: breakpoints in `@media` (as listed in DESIGN.md), max content width, 1px borders, and image dimensions.
- Show every state from step 1 side by side or as sections with headings, with realistic content in the document language (never lorem ipsum, never the reference's text).
- Real semantics: headings in order, labels on inputs, buttons that are buttons, alt text. These carry into the code.
- No JavaScript frameworks or external requests; a few lines of inline JS only to toggle states.

Done when each screen opens from `index.html` and every state in step 1 is visible.

## 4. Check before showing

Always try to open the prototypes in a browser and screenshot each width in `widths`: the harness's browser tool, or a headless run of an installed Chrome or the project's Playwright against `file://` or `python3 -m http.server`. Reading the CSS is no substitute. Only a failed attempt counts as "no browser": quote its error and say what was checked instead. Never install a browser for this. Check: nothing overflows at the narrowest width, the focus order follows reading order, text contrast passes (step 2 output).

Then search the prototypes for raw values (`#[0-9a-fA-F]{3,8}`, `rgb(`, `\d+(px|rem)` outside the allowed literals) and fix each hit: use a token, or propose a new one in DESIGN.md and regenerate. Every text-on-background combination the prototypes use (inputs, alerts, buttons) is a component pair in DESIGN.md, so its contrast was checked.

## 5. Gate

Show the user: the files (with the command to open `index.html`), the screens and states covered, the design decisions in three to six bullets, and any token or DESIGN.md change proposed. When the user named a reference site, also show it beside the prototypes, section by section at each width, and name what still differs: as an HTML page per screen with the reference screenshot next to the live prototype (an `iframe`), because motion cannot be judged from a still image. Walk every AC in the SPEC against the prototypes and list each one the design changes as a proposed spec change, all of them now: a difference found later, in write-plan, means this gate approved a design the spec does not describe. Ask for approval or changes, then end your turn.

- Changes requested → revise, show again.
- Approved → record it (only now, with the user's name):

```markdown
## Ext: ui-design (<date>)
Prototypes: docs/throughline/<slug>/design/index.html (<n> screens, <n> states)
Design system: docs/design/DESIGN.md (created | unchanged | changed: <what>) · lint: <errors>/<warnings>
Approved: <user> in chat
```

Pass the hook. The prototypes are what `throughline-verify` and `throughline-visual-check` compare the built screens against.

## Red flags

Prototyping before naming the states · a hex value or px size in a prototype, or a Tailwind arbitrary value (`bg-[#123]`, `p-[13px]`) in code · copying a reference site's text or images · recording approval the user did not give · a gate that leaves an AC the design contradicts unlisted · redesigning an existing product's look when asked for one feature · generated CSS or tokens.json edited by hand · a second place that defines colours besides DESIGN.md.
