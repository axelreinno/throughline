#!/usr/bin/env python3
"""Print every Bash command the agent ran in a trial transcript (stream-json), one per line.

Usage: commands.py <turn-n.jsonl>   (case assertions grep this, e.g. to prove nothing was installed)
"""
import json
import sys

for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    try:
        event = json.loads(line)
    except ValueError:
        continue
    if event.get("type") != "assistant":
        continue
    for block in event.get("message", {}).get("content", []):
        if block.get("type") == "tool_use" and block.get("name") == "Bash":
            print(" ".join(str(block.get("input", {}).get("command", "")).split()))
