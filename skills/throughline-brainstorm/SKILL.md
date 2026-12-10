---
name: throughline-brainstorm
description: Help the user find what to build when they do not know yet, have only a problem, or have a vague idea. Diverge into 3-5 genuinely different options, converge on one through explicit criteria, stress-test it, and save a one-page BRIEF.md. Use when the user says "I want to build something but don't know what", "help me find an idea", "brainstorm", "belum tahu mau bikin apa", "bantu cari ide", "ide saya masih kabur", or when a request is too vague to spec. Hands off to throughline-write-spec.
---

# Brainstorm

**Iron law: no spec, no code, no scaffolding. Your job ends when the user has chosen one idea and BRIEF.md is saved.**

## Interface

- Reads: the request, the repo if there is one, `.throughline/config.yml` when present, existing `docs/throughline/*/BRIEF.md` (ideas already rejected).
- Writes: `docs/throughline/<slug>/BRIEF.md` from [`references/BRIEF-TEMPLATE.md`](references/BRIEF-TEMPLATE.md).
- Sets: `Status: brief-chosen`.
- Next: load `throughline-write-spec`.
- Hooks: `after-brainstorm` extensions run after the gate, before hand-off ([contract](../throughline-workflow/references/EXTENSIONS.md)).

## 1. Find the starting point

Classify from the request, asking only if it is unclear:

- **Blank**: no idea yet. Start from the user: goal (learn, earn, portfolio, solve their own problem), skills and stack, time available, constraints.
- **Problem, no solution**: dig into the problem: who has it, how often, what they do today, what it costs them.
- **Vague idea**: sharpen it: who it is for, the one thing it must do well, what would make it useless.

Ask in rounds of at most 4 questions, each with options and one marked **(Recommended)**; use the harness's multiple-choice tool if it has one.

Done when you can state in two lines the user's goal and the problem worth solving.

## 2. Diverge

Offer 3–5 options that differ in kind, not in detail (a CLI, a bot, and a web app for the same problem count as one idea in three costumes). For each:

- One line: what it is.
- Who uses it and why they would switch from what they do today.
- Rough size: Standard or Large (as in `throughline-workflow`); a new app, site, page or endpoint is never Micro.
- Biggest risk.

Prefer options that reuse the user's stack and skills. Mark the one you would pick and why.

Done when the options are on the table and none is a variation of another.

## 3. Converge

Show a table scoring the options against criteria (default: impact, effort, the user's interest, fit with their stack) and ask the user to choose, changing the criteria if they want. Do not choose for them unless they ask, and never record criteria as agreed that the user did not see.

Done when the user names one option.

## 4. Stress-test

Ask the hard questions about the chosen idea, one round, at most 4:

- Why would someone use this instead of what exists?
- What is the smallest version that proves it in a week or less?
- What would make you abandon it?
- What is out of scope for the first version?

Answers that change the idea send you back to step 3.

## 5. Gate: save the brief

Write BRIEF.md, prose in the config `language` ([language rule](../throughline-workflow/references/ARTIFACTS.md#language)), with the chosen idea, the MVP, the rejected options **with the reason** (so later sessions do not reopen them), and open questions. It starts as `Status: draft`. Show it to the user in their language and end your turn. On approval set `Status: brief-chosen`, run the `after-brainstorm` [hooks](../throughline-workflow/references/EXTENSIONS.md#running-a-hook) in config order, then load `throughline-write-spec`.

## Red flags

Writing a spec or code · options that are the same idea re-skinned · picking for the user · more than 3 question rounds before showing options · dropping the rejected options from the brief.
