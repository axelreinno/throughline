# Interview guide

## Format

- One round = at most 4–5 questions. Ask a question only when its answer changes the spec.
- Each question offers 2–4 concrete options; put your recommendation first and mark it **(Recommended)** with a one-line reason.
- Questions that depend on an unanswered one wait for the next round.
- Text format when there is no question tool:

```
1. Who can export invoices?
   A. Only workspace admins (Recommended: matches existing billing permissions)
   B. Any workspace member
   C. Admins + accountants role (new role)
```

- Stop at 3 rounds. Anything still open becomes an assumption `A-n` or an Open Question.

## Question bank

Pick only what the request and repo leave open.

**Every change**
- Who is the primary user, and what triggers the need?
- What does success look like in numbers? What is it today (baseline), and where is it measured?
- What is explicitly out of scope for this round?
- Deadline or hard constraint (compliance, platform, budget)?

**Web**
- New repository (greenfield), or a redesign or rebuild of the frontend: framework, styling (plain CSS, Tailwind, a component library; with Tailwind, how variants and class merging are written), motion and 3D libraries if the design moves, component workbench (Storybook or none), unit and e2e test runners, hosting and how it deploys. Ask once; the answers go into one stack ADR. How components are organised (atomic design, folders) is decided later, in ui-design `## Components` or a project convention.
- New page vs. change in an existing page? Which states (loading, empty, error) matter?
- A new look, or one "like" a reference site: which parts stay (behaviour and flow, layout, content) and which must differ (colour, type, composition, surfaces, motion)? Ask before any direction is drawn; "not identical" alone does not say how far.
- Where does the real content come from (CV, existing site, CMS, the user writes it later)? Real text changes lengths and layouts, so it comes before the design gate, not after it.
- A reference that is someone else's live site: say once that layout ideas and proportions may be taken, never its text, images, logo or code, and ask whether to credit it.
- Public (SEO, unauthenticated) or behind login?

**Backend/API**
- Which roles may call it, and which data relation authorizes them? What does an outsider get (404)?
- Sync response or background job? Expected volume?
- Is a schema migration needed; can it be backward compatible?

**Mobile**
- iOS, Android, or both? Minimum OS versions?
- Must it work offline? What happens on reconnect?
- Ship via store release or remote config / OTA?

**AI app**
- Which model, and what is the fallback when it fails or times out?
- What does a correct answer look like? Who writes the first eval cases?
- Latency and cost budget per request?
- Can user input reach tools that write data or call external services? (prompt-injection boundary)
