#!/usr/bin/env python3
"""Replay throughline trials as behaviour regression tests, with headless Claude Code.

Usage:
  python3 tests/run-trials.py --validate          check every case file (no Claude, no cost)
  python3 tests/run-trials.py [--keep] [case ...]  run the cases (default: all); costs money, run before a tag

A case is tests/trials/cases/<name>.json:
  {"description": "...", "from": "examples/sample-app", "prepare": "<optional bash, run before the first commit>",
   "path": "<optional folder, relative to the project, put first on PATH; also allows gh, so give a fake one>",
   "turns": [{"say": "<user message>", "expect": [<assertion>, ...]}, ...]}

Each turn is one headless session turn (`claude -p`, resumed), isolated from the user's own plugins and
settings (--setting-sources project,local). After the turn, its assertions run in the project folder:
  {"why": "...", "exists": "<glob>"}                       a file matches
  {"why": "...", "missing": "<glob>"}                      no file matches
  {"why": "...", "file": "<glob>", "has": "<regex>"}        some matching file has the pattern (multiline)
  {"why": "...", "file": "<glob>", "lacks": "<regex>"}      no matching file has the pattern
  {"why": "...", "sh": "<command>"}                         exits 0 (bash; $TL is this repo; the turn's
                                                            transcript is ../turn-<n>.jsonl)
A failed turn stops its case. The work folder is kept on failure or with --keep.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TL = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CASES = os.path.join(TL, "tests", "trials", "cases")
TOOLS = ("Read Edit Write Glob Grep Skill WebSearch WebFetch Bash(npm:*) Bash(npx:*) Bash(node:*) Bash(git:*) "
         "Bash(bash:*) Bash(python3:*) Bash(ls:*) Bash(cat:*) Bash(grep:*) Bash(mkdir:*) Bash(curl:*) Bash(kill:*) "
         "Bash(sleep:*) Bash(echo:*) Bash(pwd:*) Bash(find:*) Bash(cp:*) Bash(head:*) Bash(tail:*) Bash(wc:*) "
         "Bash(PORT=*) Bash(time:*) Bash(sqlite3:*)")
KINDS = {"exists", "missing", "sh"}


def load_cases(names):
    paths = sorted(glob.glob(os.path.join(CASES, "*.json")))
    if names:
        paths = [p for p in paths if os.path.splitext(os.path.basename(p))[0] in names]
    return [(os.path.splitext(os.path.basename(p))[0], json.load(open(p))) for p in paths]


def problems(case):
    out = []
    if not os.path.isdir(os.path.join(TL, case.get("from", ""))):
        out.append(f"from: {case.get('from')} is not a folder in this repo")
    if not case.get("turns"):
        out.append("no turns")
    for i, turn in enumerate(case.get("turns", []), 1):
        if not turn.get("say"):
            out.append(f"turn {i}: no say")
        for a in turn.get("expect", []):
            if not a.get("why"):
                out.append(f"turn {i}: an assertion has no why")
            kind = KINDS & a.keys() or ({"file"} if "file" in a and ({"has", "lacks"} & a.keys()) else set())
            if len(kind) != 1:
                out.append(f"turn {i}: unknown assertion {a}")
            for key in ("has", "lacks"):
                if key in a:
                    try:
                        re.compile(a[key])
                    except re.error as e:
                        out.append(f"turn {i}: bad regex {a[key]!r}: {e}")
    return out


def sh(cmd, cwd, **kw):
    return subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True, text=True, **kw)


def setup(case, work):
    repo = os.path.join(work, "repo")
    shutil.copytree(os.path.join(TL, case["from"]), repo, ignore=shutil.ignore_patterns(".git", "node_modules"))
    r = sh("git init -q -b main && git config user.name 'Trial User' && git config user.email trial@example.invalid "
           "&& git add -A && git commit -qm 'chore: initial' "
           f"&& bash '{TL}/skills/throughline-workflow/scripts/init-project.sh' >/dev/null "
           + (f"&& ( {case['prepare']} ) " if case.get("prepare") else "") +
           "&& git add -A && (git diff --cached --quiet || git commit -qm 'chore: throughline init')", repo)
    if r.returncode:
        raise RuntimeError(f"setup failed: {r.stderr.strip()}")
    return repo


def turn(repo, work, n, say, session, model, path=None):
    log = os.path.join(work, f"turn-{n}.jsonl")
    cmd = ["claude", "-p", say, "--setting-sources", "project,local", "--plugin-dir", TL, "--model", model,
           "--max-turns", "120", "--permission-mode", "acceptEdits", "--allowedTools", TOOLS + (" Bash(gh:*)" if path else ""),
           "--output-format", "stream-json", "--verbose"] + (["--resume", session] if session else [])
    with open(log, "w") as f:
        env = dict(os.environ, PATH=os.path.realpath(os.path.join(repo, path)) + os.pathsep + os.environ["PATH"]) if path else None
        subprocess.run(cmd, cwd=repo, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=1800)
    result = {}
    for line in open(log):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "result":
            result = event
    reply = result.get("result") or ""
    # A turn cut off by an error or a usage limit proves nothing, even if the files happen to match.
    finished = bool(result) and not result.get("is_error") and not re.search(r"hit your \w+ limit|usage limit", reply, re.I)
    return result.get("session_id", session), float(result.get("total_cost_usd") or 0), reply, log, finished


def check(a, repo):
    env = dict(os.environ, TL=TL)
    files = lambda pattern: [p for p in glob.glob(os.path.join(repo, pattern), recursive=True) if os.path.isfile(p)]
    if "exists" in a:
        return bool(glob.glob(os.path.join(repo, a["exists"]), recursive=True))
    if "missing" in a:
        return not glob.glob(os.path.join(repo, a["missing"]), recursive=True)
    if "sh" in a:
        return sh(a["sh"], repo, env=env).returncode == 0
    texts = [open(p, encoding="utf-8", errors="replace").read() for p in files(a["file"])]
    if "has" in a:
        return any(re.search(a["has"], t, re.M) for t in texts)
    return bool(texts) and not any(re.search(a["lacks"], t, re.M) for t in texts)


def run(name, case, keep, model):
    work = tempfile.mkdtemp(prefix=f"tl-trial-{name}-")
    repo, session, cost, ok = setup(case, work), None, 0.0, True
    print(f"\n== {name}: {case.get('description', '')}\n   folder: {work}")
    for n, t in enumerate(case["turns"], 1):
        session, c, reply, log, finished = turn(repo, work, n, t["say"], session, model, case.get("path"))
        cost += c
        print(f"-- turn {n} (${c:.2f}): {t['say'][:70]}")
        if not finished:
            ok = False
            print(f"   FAIL the turn did not finish (error or usage limit): {reply[-200:]!r}")
        for a in t.get("expect", []):
            passed = check(a, repo)
            ok &= passed
            print(f"   {'ok  ' if passed else 'FAIL'} {a['why']}")
        if not ok:
            print(f"   last reply: {reply[-600:]!r}\n   transcript: {log}")
            break
    if ok and not keep:
        shutil.rmtree(work, ignore_errors=True)
    return ok, cost


def main(argv):
    names = [a for a in argv[1:] if not a.startswith("--")]
    cases = load_cases(names)
    if not cases:
        sys.exit(f"no cases found in {CASES}" + (f" named {names}" if names else ""))
    bad = {name: problems(case) for name, case in cases if problems(case)}
    for name, errs in bad.items():
        print(f"FAIL {name}: " + "; ".join(errs))
    if "--validate" in argv or bad:
        if not bad:
            print(f"ok   {len(cases)} cases valid")
        return 1 if bad else 0
    if not shutil.which("claude"):
        sys.exit("claude (Claude Code CLI) is not on PATH")
    model = os.environ.get("TL_TRIAL_MODEL", "sonnet")
    results = [(name,) + run(name, case, "--keep" in argv, model) for name, case in cases]
    print("\n" + "\n".join(f"{'ok  ' if ok else 'FAIL'} {name} (${cost:.2f})" for name, ok, cost in results))
    print(f"total ${sum(c for *_, c in results):.2f}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
