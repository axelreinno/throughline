---
version: alpha
name: "<project>"
description: "<one sentence: who it is for and the feel>"
colors:
  primary: "<hex>"
  on-primary: "<hex>"
  surface: "<hex>"
  on-surface: "<hex>"
  muted: "<hex>"
  error: "<hex>"
typography:
  headline-lg:
    fontFamily: <font>, system-ui, sans-serif
    fontSize: 2.5rem
    fontWeight: 700
    lineHeight: 1.1
  body-md:
    fontFamily: system-ui, sans-serif
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.6
  label-sm:
    fontFamily: system-ui, sans-serif
    fontSize: 0.875rem
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: 4px
  md: 8px
  full: 9999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 32px
  xl: 64px
components:
  page:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
  page-muted:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted}"
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.md}"
    padding: "{spacing.sm}"
---

# <project> design

Status: draft

## Overview

<Three words for the mood, and who it is for. References (direction only, nothing copied): name, and what we take from it (layout, rhythm, density).>

## Colors

<What each colour role is for. Every text/background pair is a component above, so its contrast is checked.>

## Typography

<Which level is used where; the font licence (system or open-licensed).>

## Layout

<Max content width, grid, breakpoints (e.g. md ≥ 768px), how the spacing scale is used.>

## Shapes

<Where each radius is used.>

## Components

<States per component (default, hover, focus, disabled, loading); variants as separate entries, e.g. button-primary-hover.>

## Do's and Don'ts

- Do: <rule>
- Don't: <rule>

## Changes

| Date | Change | Why | Approved |
|------|--------|-----|----------|
