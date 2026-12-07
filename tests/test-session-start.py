#!/usr/bin/env python3
"""Regression check for hooks/session-start. Run: python3 tests/test-session-start.py"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HOOK = os.path.join(ROOT, "hooks", "session-start")
fail = 0


def context(stdin):
    out = subprocess.run([sys.executable, HOOK], input=stdin, capture_output=True, text=True, check=True).stdout
    return json.loads(out)["hookSpecificOutput"]["additionalContext"]


def check(name, ok):
    global fail
    print(("ok   " if ok else "FAIL ") + name)
    fail |= not ok


app = context(json.dumps({"cwd": os.path.join(ROOT, "examples", "sample-app")}))
check("router is in the context", "# Throughline workflow" in app)
check("scripts folder is named", "throughline-workflow/scripts" in app)
check("language: id is announced", "language 'id'" in app)
with tempfile.TemporaryDirectory() as empty:
    check("no config: no language line", "language '" not in context(json.dumps({"cwd": empty})))
check("no stdin still works", "# Throughline workflow" in context(""))
sys.exit(fail)
