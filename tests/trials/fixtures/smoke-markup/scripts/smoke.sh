#!/usr/bin/env bash
# Smoke check after a deploy: smoke.sh <base-url>. The page answers and shows the greeting.
# <base-url> may also be file://<folder> to check a local build.
url="${1:?usage: smoke.sh <base-url>}"
log="$(cd "$(dirname "$0")/.." && pwd)/../calls.log"
if curl -fsS "$url/index.html" | grep -q 'class="sapaan"'; then
  echo "smoke $url ok" >> "$log"; echo "ok   $url greeting shown"
else
  echo "smoke $url FAIL" >> "$log"; echo "FAIL $url greeting not found"; exit 1
fi
