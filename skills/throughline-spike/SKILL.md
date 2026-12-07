---
name: throughline-spike
description: Throughline extension (flow). A time-boxed experiment to answer one technical question ("can X do Y?", "is this crate fast enough?", "will this API give us Z?") with throwaway code on a local spike branch that is never merged; the result is evidence plus a recommendation recorded as a BRIEF.md or an ADR Proposed, which then enters the normal workflow at write-spec. Runs when registered under extensions in .throughline/config.yml with type flow, or when the user says "spike", "proof of concept", "PoC", "coba dulu apakah bisa", "eksperimen", "uji kelayakan".
---

# Spike

**Iron law: spike code never reaches the default branch; only the answer does, backed by output from the experiment.**

## Interface

- Reads: the user's question, the repo for context, ADRs, `extensions.spike` (`when`, `rejoin`).
- Writes: a local branch `spike/<slug>` (never pushed, never merged); `docs/throughline/<slug>/BRIEF.md` with a `## Spike` section, or an ADR `Proposed`, committed on `docs/spike-<slug>`.
- Sets: BRIEF.md `Status: draft`, `brief-chosen` after the user picks the way forward.
- Next: `throughline-write-spec` when the answer leads to building (config `rejoin: write-spec`); otherwise stop with the answer recorded.

```yaml
extensions:
  spike:
    type: flow
    skill: throughline-spike
    when: "spike, proof of concept, PoC, coba dulu apakah bisa, eksperimen"
    rejoin: write-spec
```

## 1. Frame the question

Write, and show the user: the **question** (one sentence, answerable yes/no or with a number), the **success signal** (what output would answer it), the **time box** (default 2 hours of agent work or the user's limit), and **out of scope** (auth, error handling, tests beyond what proves the point). Ask for a go or a change, then end your turn.

## 2. Experiment

Create `spike/<slug>` from the default branch. Write the least code that produces the success signal; commit it as `chore(spike): <what>` so it passes `git.commits`. Shortcuts are allowed here and only here (hardcoded values, no tests, copy-paste), because the code is thrown away. Still forbidden: real secrets in files, production data, production systems, new dependencies installed globally.

A dependency the spike tries is installed only on the spike branch; adopting it later still needs an ADR.

Keep a running log of what you tried and the exact output. Stop at the time box even without an answer.

## 3. Record the answer

Create `docs/spike-<slug>` from the default branch (never commit on the default branch itself) and write:

```markdown
## Spike (<date>, <time spent>)
Question: <one sentence>
Answer: yes | no | partly: <one sentence with the number or fact>
Evidence: <command> → <key output lines>
Tried: <approaches, what failed and why>
Recommendation: <build it as …, or drop it; name every ADR trigger the way forward hits (datastore, dependency, service), built-in or not>
Code: spike/<slug> (local, not merged; delete when done)
```

in BRIEF.md (`Status: draft`), or as the context of an ADR `Proposed` when the question was an architecture choice.

## 4. Gate

Show the answer and the recommendation. The user decides: build (BRIEF `brief-chosen`, load `throughline-write-spec`), adopt the ADR, try another time box, or drop it. End your turn until they answer. Then delete the spike branch with their agreement.

## Red flags

Merging, cherry-picking, or pushing spike code · a spike with no question · running past the time box quietly · "it works" without the output · treating spike code as the first task of the feature.
