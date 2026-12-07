# Design: <project>

Status: draft            <!-- draft until the ui-design gate approves it; later changes are proposed and logged -->
Values from docs/design/tokens.json; CSS generated into <css_out> (do not edit)

## Direction

<Three words for the mood, and one sentence on who it is for.>
References (direction only, nothing copied): <name — what we take from it: layout, rhythm, density>

## Typography

| Role | Token | Font, size / line height | Use |
|------|-------|--------------------------|-----|
| Display | `font.display` | <font>, <size>/<lh> | page titles |
| Body | `font.body` | <font>, <size>/<lh> | paragraphs, inputs |
| Mono | `font.mono` | <font> | code, numbers |

## Colour roles

| Role | Token | Light | Pairs with (contrast) |
|------|-------|-------|-----------------------|
| Background | `color.bg` | <hex> | `color.fg` (<ratio>:1) |
| Text | `color.fg` | <hex> | |
| Muted text | `color.muted` | <hex> | `color.bg` (<ratio>:1) |
| Accent | `color.accent` | <hex> | `color.on-accent` (<ratio>:1) |
| Danger | `color.danger` | <hex> | |

## Space, radius, breakpoints

Spacing scale: `space.1`… `space.8` (<base> step). Radius: `radius.sm`, `radius.md`, `radius.full`.
Breakpoints: <name> ≥ <width>. Layout: <max content width, grid>.

## Components

| Component | States | Notes |
|-----------|--------|-------|
| Button | default, hover, focus, disabled, loading | <primary/secondary rules> |

## Do and don't

- Do: <rule>
- Don't: <rule>

## Changes

| Date | Change | Why | Approved |
|------|--------|-----|----------|
