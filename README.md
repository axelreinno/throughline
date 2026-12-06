# Throughline

A strict pipeline of agent skills from idea to production, for web, backend/API, mobile, and AI apps. Works with Claude Code, Codex, Cursor, OpenCode, and Gemini CLI.

```
write-spec → write-plan → implement → verify → review → ship
   SPEC.md     PLAN.md     TDD+commits  evidence  findings  PR→CI→merge→deploy→smoke
                        debug (support, called from any stage)
```

**Lego bricks**: every skill works on its own (install just `verify` or `debug`), and they snap together through shared files when installed together. See the contract in [AGENTS.md](AGENTS.md).

Each stage ends on a gate (user approval or fresh evidence) and writes its state to `docs/throughline/<slug>/`, so any agent or session can resume. `throughline-workflow` reads the `Status:` line and routes to the right stage.

## Install

Claude Code (plugin):
```
/plugin marketplace add <path-or-github-repo>
/plugin install throughline@throughline
```

Any agent (copy into user skill folders):
```
bash scripts/install.sh            # claude + agents (.agents/skills) + gemini
bash scripts/install.sh claude     # just one
PROJECT=1 bash scripts/install.sh  # into the current repo
SKILLS="verify debug" bash scripts/install.sh claude   # only some bricks
```

## Per-project setup

Settings live in `.throughline/config.yml` (the skills offer to create it the first time):

```yaml
version: 1
language: en
stack: { type: web, framework: nextjs }
commands: { test: pnpm test, lint: pnpm lint, typecheck: pnpm typecheck, build: pnpm build, evals: none }
ship: { default_branch: main, pr: gh, deploy: "auto on merge via Vercel", smoke: "curl -fsS https://example.com/api/health", rollback: "vercel rollback", auto_merge: false }
```

## Credits

Ideas from [obra/superpowers](https://github.com/obra/superpowers) (gated workflow, verification), [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (lifecycle coverage), [mattpocock/skills](https://github.com/mattpocock/skills) (spec → tickets → implement → PR, PR risk block), and [hermasyp/snowman](https://github.com/hermasyp/snowman) (structured interview, completion criteria, installer).
