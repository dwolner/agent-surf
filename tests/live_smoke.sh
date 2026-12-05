#!/bin/bash
# Live check against real sites. Expected results as of 2026-12-04; a change here is a finding.
cd "$(dirname "$0")/.."
fail=0
check() { # want url [expect]
  local want=$1 url=$2 exp=${3:-}
  local args=(--json); [ -n "$exp" ] && args+=(--expect "$exp")
  out=$(bin/agent-surf "${args[@]}" "$url" 2>/tmp/agent-surf-smoke.err); code=$?
  layers=$(printf '%s' "$out" | python3 -c 'import json,sys
try: print(" > ".join(json.load(sys.stdin)["layers"]))
except Exception: print("-")')
  mark=ok; [ "$code" = "$want" ] || { mark=CHANGED; fail=1; }
  printf '%-8s exit %s (want %s)  %-28s %s\n' "$mark" "$code" "$want" "$layers" "$url"
}
check 0 "https://www.reddit.com/r/ClaudeCode/comments/1yb2j3z/claude_code_cant_read_reddit_so_i_built_an_mcp/" EntropyMagnets
check 0 "https://www.npmjs.com/package/react"
check 2 "https://www.scrapingcourse.com/cloudflare-challenge"
exit $fail
