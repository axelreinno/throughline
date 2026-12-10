#!/usr/bin/env python3
"""Regression check for hooks/pre-tool-use (guardrail layer C). Run: python3 tests/test-pre-tool-use.py"""
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "pre-tool-use")

def run(tool, inp, cwd):
    out = subprocess.run(["python3", HOOK], input=json.dumps({"tool_name": tool, "tool_input": inp, "cwd": cwd}),
                         capture_output=True, text=True)
    if out.returncode:
        return "error: " + out.stderr.strip()[-120:]
    return json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"] if out.stdout.strip() else "allow"

with tempfile.TemporaryDirectory() as tmp:
    cwd = os.path.join(tmp, "repo")
    git = lambda *a: subprocess.run(["git", "-C", cwd, *a], check=True, capture_output=True)
    subprocess.run(["git", "init", "-q", "-b", "main", cwd], check=True)
    git("commit", "-q", "--allow-empty", "-m", "init")
    on_main = ("deny", "Bash", {"command": "git push"})
    print("ok  " if run(*on_main[1:], cwd) == "deny" else "FAIL", "deny  | Bash: git push (on main)")
    bad = run(*on_main[1:], cwd) != "deny"
    git("checkout", "-qb", "feat/x")
    cases = [
        ("deny", "Bash", {"command": "git push --force origin feat/x"}),
        ("deny", "Bash", {"command": "git push -f"}),
        ("deny", "Bash", {"command": "git push origin +feat/x"}),
        ("ask", "Bash", {"command": "git push --force-with-lease origin feat/x"}),
        ("deny", "Bash", {"command": "git push origin main"}),
        ("deny", "Bash", {"command": "git push origin HEAD:refs/heads/main"}),
        ("deny", "Bash", {"command": "npm test && git commit -m wip --no-verify"}),
        ("deny", "Bash", {"command": "git commit -n -m wip"}),
        ("deny", "Bash", {"command": "git config core.hooksPath /dev/null"}),
        ("deny", "Bash", {"command": "rm -rf /"}),
        ("deny", "Bash", {"command": "rm -rf ../other-project"}),
        ("ask", "Bash", {"command": "rm -rf ~/Library/Caches"}),
        ("deny", "Bash", {"command": "echo KEY=1 >> .env"}),
        ("deny", "Write", {"file_path": cwd + "/.env.local", "content": "x"}),
        ("ask", "Bash", {"command": "vercel deploy --prod"}),
        ("allow", "Bash", {"command": "git push -u origin feat/x"}),
        ("allow", "Bash", {"command": "git push"}),
        ("allow", "Bash", {"command": "rm -rf node_modules dist"}),
        ("allow", "Write", {"file_path": cwd + "/.env.example", "content": "KEY="}),
        ("allow", "Bash", {"command": "git commit -m 'fix: total (T1)'"}),
        ("allow", "Bash", {"command": "bash skills/throughline-workflow/scripts/init-project.sh"}),
    ]
    for want, tool, inp in cases:
        got = run(tool, inp, cwd)
        bad += got != want
        print("ok  " if got == want else "FAIL", f"{want:5} | {tool}: {inp.get('command') or os.path.basename(inp['file_path'])}" + ("" if got == want else f"  (got {got})"))
    # E1-12: the first push of main to an empty remote creates the default branch: ask, not deny; later: deny.
    remote = os.path.join(tmp, "remote.git")
    subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
    git("remote", "add", "origin", remote)
    for want, label in (("ask", "first push of main to an empty remote"), ("deny", "push to main once the remote has branches")):
        got = run("Bash", {"command": "git push -u origin main"}, cwd)
        bad += got != want
        print("ok  " if got == want else "FAIL", f"{want:5} | {label}" + ("" if got == want else f"  (got {got})"))
        git("push", "-q", "origin", "feat/x")
sys.exit(1 if bad else 0)
