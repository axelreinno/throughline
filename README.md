# spec2ship

A strict pipeline of agent skills from idea to production, for web, backend/API, mobile, and AI apps. Works with Claude Code, Codex, Cursor, OpenCode, and Gemini CLI.

```
write-spec → write-plan → implement → verify → review → ship
   SPEC.md     PLAN.md     TDD+commits  evidence  findings  PR→CI→merge→deploy→smoke
                        debug (support, called from any stage)
```

**Lego bricks**: every skill works on its own (install just `verify` or `debug`), and they snap together through shared files when installed together. See the contract in [AGENTS.md](AGENTS.md).

Each stage ends on a gate (user approval or fresh evidence) and writes its state to `docs/specs/<slug>/`, so any agent or session can resume. `using-spec2ship` reads the `Status:` line and routes to the right stage.

## Install

Claude Code (plugin):
```
/plugin marketplace add <path-or-github-repo>
/plugin install spec2ship@spec2ship
```

Any agent (copy into user skill folders):
```
bash scripts/install.sh            # claude + agents (.agents/skills) + gemini
bash scripts/install.sh claude     # just one
PROJECT=1 bash scripts/install.sh  # into the current repo
SKILLS="verify debug" bash scripts/install.sh claude   # only some bricks
```

## Per-project setup

Add to the project's `AGENTS.md` or `CLAUDE.md` (the skills ask for it the first time if missing):

```markdown
## spec2ship
- Stack: web, Next.js
- Test: pnpm test
- Lint / typecheck: pnpm lint && pnpm typecheck
- Build: pnpm build
- Evals (AI apps): none
- Default branch: main
- PR: gh
- Deploy: auto on merge via Vercel
- Smoke check: curl -fsS https://example.com/api/health
- Rollback: vercel rollback
- Auto-merge allowed: no
```

## Credits

Ideas from [obra/superpowers](https://github.com/obra/superpowers) (gated workflow, verification), [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (lifecycle coverage), [mattpocock/skills](https://github.com/mattpocock/skills) (spec → tickets → implement → PR, PR risk block), and [hermasyp/snowman](https://github.com/hermasyp/snowman) (structured interview, completion criteria, installer).
