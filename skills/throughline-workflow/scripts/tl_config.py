#!/usr/bin/env python3
"""Read .throughline/config.yml (searched upward from the current directory).

Usage:
  tl_config.py get <dotted.key> [default]   print a value; lists print space-separated
  tl_config.py root                         print the project root (folder holding .throughline/)

YAML is parsed with PyYAML when installed, else with Ruby (ships with macOS).
Without either, values fall back to the defaults the caller passes.
"""
import json
import os
import subprocess
import sys


def find_config(start=None):
    d = os.path.abspath(start or os.getcwd())
    while True:
        path = os.path.join(d, ".throughline", "config.yml")
        if os.path.isfile(path):
            return path
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def load(start=None):
    path = find_config(start)
    if not path:
        return {}
    try:
        import yaml
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except ImportError:
        pass
    try:
        out = subprocess.run(
            ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]) || {})", path],
            capture_output=True, text=True, check=True,
        ).stdout
        return json.loads(out)
    except (OSError, subprocess.CalledProcessError, ValueError):
        print(f"throughline: cannot parse {path} (install PyYAML or Ruby); using defaults", file=sys.stderr)
        return {}


def get(cfg, key, default=None):
    cur = cfg
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "get":
        value = get(load(), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
        print(" ".join(map(str, value)) if isinstance(value, list) else ("" if value is None else value))
    elif len(sys.argv) == 2 and sys.argv[1] == "root":
        path = find_config()
        print(os.path.dirname(os.path.dirname(path)) if path else "")
    else:
        sys.exit(__doc__)
