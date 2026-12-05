#!/bin/bash
# Install agent-surf on this Mac. Safe to run again: it only changes what's missing.
#   .venv/            Python with curl_cffi and lxml
#   build/challenge   the bot-check solver, compiled with Deno (no network or file access)
#   ~/.local/bin/agent-surf           -> bin/agent-surf
#   ~/.claude/skills/web-scraping    -> skill/
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO"

for cmd in deno python3; do
  command -v "$cmd" >/dev/null || { echo "missing: $cmd (install with: brew install $cmd)"; exit 1; }
done

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  echo "created .venv"
fi
.venv/bin/pip install -q --disable-pip-version-check curl_cffi==0.17.0 lxml==6.2.1

if [ ! -x build/challenge ] || [ challenge/challenge.mjs -nt build/challenge ] || [ challenge/deno.lock -nt build/challenge ]; then
  mkdir -p build
  (cd challenge && deno install --frozen -q && deno compile -q --frozen --no-prompt \
    --allow-env=WS_NO_BUFFER_UTIL,WS_NO_UTF_8_VALIDATE --output ../build/challenge challenge.mjs)
  echo "built build/challenge"
fi

# Link SRC to DST only if DST is absent or already one of our links. Never replace anything else.
link() {
  local src=$1 dst=$2
  if [ ! -e "$src" ]; then echo "skip: $src not there yet"; return; fi
  if [ -L "$dst" ]; then
    case "$(readlink "$dst")" in "$REPO"/*) [ "$(readlink "$dst")" = "$src" ] && return ;; *) echo "skip: $dst links elsewhere"; return ;; esac
  elif [ -e "$dst" ]; then
    echo "skip: $dst exists"; return
  fi
  mkdir -p "$(dirname "$dst")"
  ln -sfn "$src" "$dst"
  echo "linked $dst"
}
link "$REPO/bin/agent-surf" "$HOME/.local/bin/agent-surf"
link "$REPO/skill" "$HOME/.claude/skills/web-scraping"

answer=$(printf '%s' '{"url":"https://example.com/","html":"<html><script>location.href=\"/next\"</script></html>"}' | build/challenge)
case "$answer" in
  *'"url":"https://example.com/next"'*) echo "self-test OK" ;;
  *) echo "self-test FAILED: solver answered: $answer"; exit 1 ;;
esac
