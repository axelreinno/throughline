#!/usr/bin/env python3
"""Consistency checks for the shipped extensions. Run: python3 tests/test-extensions.py"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = os.path.join(ROOT, "skills")
WF = os.path.join(SKILLS, "throughline-workflow")
TOKENS = os.path.join(SKILLS, "throughline-ui-design", "scripts", "tokens-to-css.py")
sys.path.insert(0, os.path.join(WF, "scripts"))
from tl_config import load  # noqa: E402

fail = 0


def check(name, ok, detail=""):
    global fail
    print(("ok   " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    fail |= not ok


def read(path):
    with open(path) as f:
        return f.read()


# 1. Catalog rows in EXTENSIONS.md match skill folders and their descriptions.
ext_md = read(os.path.join(WF, "references", "EXTENSIONS.md"))
catalog = ext_md.split("## Extensions that ship with throughline", 1)[1].split("\n## ", 1)[0]
rows = re.findall(r"^\| `([a-z0-9-]+)` \| (hook|flow) \| ([a-z-]+) \|", catalog, re.M)
points = set(re.findall(r"^\| `([a-z-]+)` \| throughline-", ext_md, re.M))
check("catalog lists 20 extensions", len(rows) == 20, f"found {len(rows)}")
for name, kind, at in rows:
    path = os.path.join(SKILLS, f"throughline-{name}", "SKILL.md")
    if not os.path.isfile(path):
        check(f"{name}: skill exists", False, path)
        continue
    desc = re.search(r"^description: (.*)$", read(path), re.M).group(1)
    if kind == "hook":
        check(f"{name}: hook point '{at}' is valid", at in points)
        head = desc.split(")", 1)[0]
        check(f"{name}: description names {at}", head.startswith("Throughline extension (hook,") and at in head, head)
        check(f"{name}: writes ## Ext: {name}", f"## Ext: {name}" in read(path))
    else:
        check(f"{name}: description says flow", "extension (flow)" in desc, desc[:80])

listed = {f"throughline-{n}" for n, _, _ in rows}
for d in sorted(os.listdir(SKILLS)):
    p = os.path.join(SKILLS, d, "SKILL.md")
    if os.path.isfile(p) and "Throughline extension" in read(p):
        check(f"{d}: is in the catalog", d in listed)

# 1b. Each stage skill runs its hook points in a step, not only in its Interface.
for point, runners in re.findall(r"^\| `([a-z-]+)` \| (throughline-[^|]+)\|", ext_md, re.M):
    for runner in re.findall(r"throughline-[a-z-]+", runners):
        body = read(os.path.join(SKILLS, runner, "SKILL.md")).split("\n## 1.", 1)[-1]
        check(f"{runner} runs `{point}` in a step", f"`{point}`" in body)

# 2. Every relative markdown link in skills resolves.
broken = []
for d in os.listdir(SKILLS):
    for dirpath, _, files in os.walk(os.path.join(SKILLS, d)):
        for fn in files:
            if not fn.endswith(".md"):
                continue
            p = os.path.join(dirpath, fn)
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", read(p)):
                if "://" in target:
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(dirpath, target))):
                    broken.append(f"{os.path.relpath(p, ROOT)} -> {target}")
check("relative links in skills resolve", not broken, "; ".join(broken))

# 3. The reference config parses and its extensions point at real skills.
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, ".throughline"))
    with open(os.path.join(WF, "references", "config.yml")) as src, open(os.path.join(tmp, ".throughline", "config.yml"), "w") as dst:
        dst.write(src.read())
    cfg = load(tmp)
exts = cfg.get("extensions") or {}
check("reference config parses with extensions", bool(exts))
for name, e in exts.items():
    check(f"config {name}: skill exists", os.path.isdir(os.path.join(SKILLS, e.get("skill", ""))))

# 4. tokens-to-css.py: example passes, low contrast and broken aliases fail.
def run_tokens(data):
    with tempfile.TemporaryDirectory() as tmp:
        src, out = os.path.join(tmp, "tokens.json"), os.path.join(tmp, "css", "tokens.css")
        with open(src, "w") as f:
            json.dump(data, f)
        r = subprocess.run([sys.executable, TOKENS, src, out], capture_output=True, text=True)
        css = read(out) if os.path.exists(out) else ""
        return r.returncode, css, r.stderr

example = json.load(open(os.path.join(SKILLS, "throughline-ui-design", "references", "tokens.example.json")))
code, css, err = run_tokens(example)
check("tokens: example compiles and passes contrast", code == 0, err)
check("tokens: alias becomes var()", "--color-link: var(--color-accent);" in css)
check("tokens: font list joined", "--font-body: Inter, system-ui, sans-serif;" in css)

grey = {"$extensions": {"throughline": {"contrast": [["color.fg", "color.bg"]]}},
        "color": {"bg": {"$type": "color", "$value": "#ffffff"}, "fg": {"$type": "color", "$value": "#aaaaaa"}}}
code, _, err = run_tokens(grey)
check("tokens: #aaa on white fails AA", code == 1 and "FAIL" in err, err)
grey["$extensions"]["throughline"]["contrast"] = [["color.fg", "color.bg", "large"]]
grey["color"]["fg"]["$value"] = "#888888"
code, _, err = run_tokens(grey)
check("tokens: #888 on white passes AA large (3:1)", code == 0, err)
code, _, err = run_tokens({"color": {"a": {"$type": "color", "$value": "{color.missing}"}}})
check("tokens: missing alias fails", code == 1 and "does not resolve" in err, err)
code, css, _ = run_tokens({"space": {"2": {"$type": "dimension", "$value": {"value": 0.5, "unit": "rem"}}}})
check("tokens: object dimension", code == 0 and "--space-2: 0.5rem;" in css)

sys.exit(fail)
