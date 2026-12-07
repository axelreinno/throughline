#!/usr/bin/env python3
"""Regression check for skills/throughline-workflow/scripts/status.py. Run: python3 tests/test-status.py"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STATUS = os.path.join(ROOT, "skills", "throughline-workflow", "scripts", "status.py")
HOOK = os.path.join(ROOT, "hooks", "session-start")
CONFIG = """language: en
extensions:
  ui-design: { type: hook, skill: throughline-ui-design, at: [after-spec] }
  env-setup: { type: hook, skill: throughline-env-setup, at: [before-implement] }
  security-audit: { type: hook, skill: throughline-security-audit, at: [after-review], required: true }
  spike: { type: flow, skill: throughline-spike, when: "spike", rejoin: write-spec }
"""
fail = 0


def check(name, ok, detail=""):
    global fail
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"\n     {detail}"))
    fail |= not ok


def project(docs):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, ".throughline"))
    with open(os.path.join(d, ".throughline", "config.yml"), "w") as f:
        f.write(CONFIG)
    for path, text in docs.items():
        full = os.path.join(d, "docs", "throughline", path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
    return d


def run(d, *args):
    r = subprocess.run([sys.executable, STATUS, "--check", *args, d], capture_output=True, text=True)
    return r.returncode, r.stdout


SPEC_OK = "# X\n\nStatus: spec-approved\nSize: Standard\n"
PLAN = "# Plan\n\nStatus: {}\n\n## Tasks\n- [x] T1\n\n## Log\n## Verify\n{}\n## Review\n{}\n## Ship\n"

code, out = run(tempfile.mkdtemp())
check("no docs: nothing to report", code == 0 and "no work in progress" in out, out)

code, out = run(project({"a/SPEC.md": SPEC_OK}))
check("spec-approved without ui-design record: missing hook, exit 1",
      code == 1 and "missing hook: ui-design (after-spec" in out and "next: throughline-write-plan" in out, out)

code, out = run(project({"a/SPEC.md": SPEC_OK + "\n## Ext: ui-design (2026-12-07)\nskipped: no screens\n"}))
check("a skipped record counts as run", code == 0, out)

code, out = run(project({"a/SPEC.md": SPEC_OK.replace("Standard", "Micro")}))
check("Micro work skips after-spec hooks", code == 0, out)

code, out = run(project({"fix-total/SPEC.md": "# Fix\nStatus: draft\nOwner: a · Size: Micro\n",
                         "fix-total/PLAN.md": PLAN.format("implementing", "", "")}))
check("bugfix awaiting confirmation: no contradiction, no hook yet",
      code == 0 and "fix-total: draft" in out and "throughline-bugfix" in out, out)

code, out = run(project({"fix-total/SPEC.md": "# Fix\nStatus: spec-approved\nOwner: a · Size: Micro\n",
                         "fix-total/PLAN.md": PLAN.format("implementing", "", "")}))
check("confirmed bugfix needs before-implement hooks", code == 1 and "env-setup (before-implement" in out, out)

code, out = run(project({"a/SPEC.md": "# X\nStatus: draft\n", "a/PLAN.md": PLAN.format("plan-approved", "", "")}))
check("plan approved on a draft spec is a contradiction", code == 1 and "SPEC.md is still draft" in out, out)

done = SPEC_OK + "\n## Ext: ui-design\nok\n"
code, out = run(project({"a/SPEC.md": done, "a/PLAN.md": PLAN.format("verified", "", "") + "\n## Ext: env-setup\nok\n"}))
check("verified with an empty ## Verify is a contradiction", code == 1 and "`## Verify` is empty" in out, out)

code, out = run(project({"a/SPEC.md": done, "a/PLAN.md": PLAN.format("verified", "<!-- filled by verify -->", "")
                         + "\n## Ext: env-setup\nok\n"}))
check("a comment does not fill a section", code == 1 and "`## Verify` is empty" in out, out)

code, out = run(project({"a/SPEC.md": done, "a/PLAN.md": PLAN.format("reviewed", "- AC-1: ✅ test", "- none")
                         + "\n## Ext: env-setup\nok\n"}))
check("reviewed without the required after-review hook", code == 1 and "security-audit (after-review, required)" in out, out)

shipped = PLAN.format("shipped", "- AC-1 ✅", "- none") + "merged abc123\n\n## Ext: env-setup\nok\n## Ext: security-audit\nok\n"
code, out = run(project({"a/SPEC.md": done.replace("spec-approved", "shipped"), "a/PLAN.md": shipped}))
check("clean shipped work is not listed", code == 0 and "no work in progress" in out, out)

d = project({"a/SPEC.md": SPEC_OK, "b/SPEC.md": "# Y\nStatus: draft\n"})
code, out = run(d, "--slug", "b")
check("--slug limits the report", code == 0 and "b: draft" in out and "a:" not in out, out)

ctx = json.loads(subprocess.run([sys.executable, HOOK], input=json.dumps({"cwd": d}), capture_output=True, text=True,
                                check=True).stdout)["hookSpecificOutput"]["additionalContext"]
check("session start shows the status", "missing hook: ui-design" in ctx and "Work in progress" in ctx, ctx[-600:])
sys.exit(fail)
