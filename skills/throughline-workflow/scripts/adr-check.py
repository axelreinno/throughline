#!/usr/bin/env python3
"""List the ADR triggers a branch fires, from the files it changes.

Usage: adr-check.py [base]     base defaults to ship.default_branch, else main

Looks at committed changes (base...HEAD) plus uncommitted ones. File patterns come from
adr.paths in .throughline/config.yml, merged over the defaults below. Added lines in
dependency manifests are also scanned for datastore and LLM client libraries.
Prints one "trigger: file" line per hit. Every hit needs an Accepted ADR or a reason it is
not one; the agent decides, this script only finds candidates.
"""
import fnmatch
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_config import get, load  # noqa: E402

DEFAULT_PATHS = {
    "dependency": ["package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "go.mod",
                   "pyproject.toml", "requirements*.txt", "Pipfile", "poetry.lock", "pubspec.yaml", "Cargo.toml",
                   "Gemfile", "build.gradle*", "Podfile", "composer.json"],
    "breaking-migration": ["**/migrations/**", "**/migrate/**", "**/*.sql", "**/schema.prisma"],
    "public-api": ["**/openapi*.yaml", "**/openapi*.yml", "**/openapi*.json", "**/*.graphql", "**/*.proto"],
    "auth": ["**/auth/**", "**/*auth*.*"],
    "infra": ["**/Dockerfile*", "**/docker-compose*", "**/*.tf", "infra/**", "terraform/**", "k8s/**", "helm/**",
              ".github/workflows/**", "vercel.json", "fly.toml", "netlify.toml"],
}
LIBS = {
    "datastore": r"\b(pg|postgres|mysql2?|sqlite3?|mongodb|mongoose|redis|ioredis|prisma|drizzle-orm|typeorm|sequelize|"
                 r"psycopg2?|sqlalchemy|pymongo|elasticsearch|kafkajs|amqplib|bullmq)\b",
    "llm-provider": r"(\bopenai\b|@anthropic-ai/sdk|\banthropic\b|@google/genai|google-genai|google-generativeai|"
                    r"\bcohere\b|mistralai|\bollama\b|\blangchain\b|@ai-sdk/)",
}


def sh(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def matches(path, pattern):
    return (fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(path, pattern.removeprefix("**/"))
            or ("/" not in pattern and fnmatch.fnmatch(os.path.basename(path), pattern)))


def main():
    cfg = load()
    base = sys.argv[1] if len(sys.argv) > 1 else get(cfg, "ship.default_branch", "main")
    files = set(sh("git", "diff", "--name-only", f"{base}...HEAD").split())
    files |= set(sh("git", "diff", "--name-only", "HEAD").split())
    files |= set(sh("git", "ls-files", "--others", "--exclude-standard").split())
    paths = {**DEFAULT_PATHS, **(get(cfg, "adr.paths", {}) or {})}
    enabled = set(get(cfg, "adr.triggers", []) or []) or set(paths) | set(LIBS)

    hits = []
    for f in sorted(files):
        for trigger, patterns in paths.items():
            if trigger in enabled and any(matches(f, p) for p in patterns):
                hits.append((trigger, f))
        if any(matches(f, p) for p in paths.get("dependency", [])):
            added = "\n".join(line[1:] for line in sh("git", "diff", base, "--", f).splitlines()
                              if line.startswith("+") and not line.startswith("+++"))
            if not added and f in sh("git", "ls-files", "--others", "--exclude-standard"):
                added = open(f).read()
            for trigger, rx in LIBS.items():
                for m in sorted(set(re.findall(rx, added))):
                    name = m if isinstance(m, str) else next(x for x in m if x)
                    if trigger in enabled:
                        hits.append((trigger, f"{f} ({name})"))

    if not hits:
        print("no ADR triggers")
    for trigger, where in hits:
        print(f"{trigger}: {where}")


if __name__ == "__main__":
    main()
