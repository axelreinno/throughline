#!/usr/bin/env python3
"""Where each piece of work stands, read from its documents instead of from memory.

Usage: status.py [--check] [--slug <slug>] [project dir]

For each docs/throughline/<slug>/ it prints the Status, the next stage, every hook registered at a point the
work has already passed that left no `## Ext: <name>` section, and every document that contradicts its Status.
--check: exit 1 when anything is missing or contradicts (ship's pre-flight uses it). Otherwise exit 0.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_config import find_config, get, load  # noqa: E402

ORDER = ["draft", "brief-chosen", "spec-approved", "plan-approved", "implementing", "implemented", "verified",
         "reviewed", "shipped"]
# Hook points a piece of work has passed once it reaches a status.
PASSED = {"brief-chosen": ["after-brainstorm"], "spec-approved": ["after-spec"], "plan-approved": ["after-plan"],
          "implementing": ["before-implement"], "verified": ["after-verify"], "reviewed": ["after-review"],
          "shipped": ["before-ship", "after-ship"]}
PLANNING = {"after-brainstorm", "after-spec", "after-plan"}  # Micro work and bugfixes skip these stages
NEXT = {"brief-chosen": "throughline-write-spec", "spec-approved": "throughline-write-plan",
        "plan-approved": "throughline-implement", "implementing": "throughline-implement",
        "implemented": "throughline-verify", "verified": "throughline-review", "reviewed": "throughline-ship",
        "shipped": "done"}
# Sections PLAN.md must have filled once it reaches a status.
FILLED = {"verified": "## Verify", "reviewed": "## Review", "shipped": "## Ship"}


def status_of(text):
    m = re.search(r"^Status:\s*([a-z-]+)", text or "", re.M)
    return m.group(1) if m and m.group(1) in ORDER else None


def section_filled(text, heading):
    m = re.search(rf"^{re.escape(heading)}\b.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return bool(m and re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip())


def hooks(cfg):
    for name, ext in (get(cfg, "extensions", {}) or {}).items():
        if isinstance(ext, dict) and ext.get("type") == "hook":
            at = ext.get("at") or []
            yield name, at if isinstance(at, list) else [at], bool(ext.get("required"))


def feature(folder, slug, cfg):
    """Return (current status, next stage, problems) for one docs/throughline/<slug>/ folder."""
    docs = {}
    for name in ("BRIEF.md", "SPEC.md", "PLAN.md"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as f:
                docs[name] = f.read()
    brief, spec, plan = (status_of(docs.get(n)) for n in ("BRIEF.md", "SPEC.md", "PLAN.md"))
    fix = slug.startswith("fix-")
    size = re.search(r"Size:\s*(Micro|Standard|Large)", docs.get("SPEC.md", ""))
    short = fix or (size and size.group(1) == "Micro")

    # PLAN.md counts only once the spec is approved; a draft spec holds the work at the spec gate.
    if spec in ("spec-approved", "shipped") and plan and plan != "draft":
        current = max(spec, plan, key=ORDER.index)
    else:
        current = spec or brief or "draft"
    if current == "draft":
        nxt = ("throughline-bugfix (fix awaits confirmation)" if fix else
               "throughline-write-spec (spec awaits approval)" if "SPEC.md" in docs else
               "throughline-brainstorm (brief awaits a choice)")
    elif current == "spec-approved" and plan == "draft":
        nxt = "throughline-write-plan (plan awaits approval)"
    elif fix and current in ("spec-approved", "plan-approved", "implementing"):
        nxt = "throughline-bugfix"
    elif current == "verified" and short:
        nxt = "throughline-ship" if not fix else "throughline-review"
    else:
        nxt = NEXT[current]

    problems = []
    passed = set()
    for st in ORDER[1:ORDER.index(current) + 1] if current != "draft" else []:
        passed.update(PASSED.get(st, []))
    if "BRIEF.md" not in docs:
        passed.discard("after-brainstorm")
    if short:
        passed -= PLANNING
    alltext = "\n".join(docs.values())
    for name, at, required in hooks(cfg):
        for point in at:
            if point in passed and not re.search(rf"^## Ext: {re.escape(name)}\b", alltext, re.M):
                problems.append(f"missing hook: {name} ({point}, {'required' if required else 'optional'}) "
                                f"has no `## Ext: {name}` section; run it before {nxt.split(' ')[0]}")
    if not fix and spec == "draft" and plan and plan != "draft":
        problems.append(f"contradiction: PLAN.md is {plan} but SPEC.md is still draft")
    plan_text = docs.get("PLAN.md", "")
    for st, heading in FILLED.items():
        if plan and ORDER.index(plan) >= ORDER.index(st) and not section_filled(plan_text, heading):
            problems.append(f"contradiction: PLAN.md is {plan} but `{heading}` is empty")
    if spec == "shipped" and plan and plan != "shipped":
        problems.append(f"contradiction: SPEC.md is shipped but PLAN.md is {plan}")
    return current, nxt, problems


def report(root, only=None):
    """Lines describing every piece of work under <root>/docs/throughline, and the number of problems."""
    base = os.path.join(root, "docs", "throughline")
    if not os.path.isdir(base):
        return [], 0
    cfg = load(root)
    lines, count = [], 0
    for slug in sorted(os.listdir(base)):
        folder = os.path.join(base, slug)
        if not os.path.isdir(folder) or (only and slug != only):
            continue
        current, nxt, problems = feature(folder, slug, cfg)
        if current == "shipped" and not problems:
            continue
        lines.append(f"- {slug}: {current} → next: {nxt}")
        lines += [f"  {p}" for p in problems]
        count += len(problems)
    return lines, count


def main(argv):
    check = "--check" in argv
    only = argv[argv.index("--slug") + 1] if "--slug" in argv and argv.index("--slug") + 1 < len(argv) else None
    rest = [a for i, a in enumerate(argv[1:], 1) if not a.startswith("--") and argv[i - 1] != "--slug"]
    start = rest[0] if rest else os.getcwd()
    config = find_config(start)
    root = os.path.dirname(os.path.dirname(config)) if config else os.path.abspath(start)
    lines, count = report(root, only)
    print("\n".join(["throughline status (docs/throughline/):"] + lines) if lines else "throughline status: no work in progress")
    return 1 if check and count else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
