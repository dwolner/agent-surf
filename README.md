# agent-surf

Fetch pages from sites that block bots, without a browser and without Docker. Used by scripts (the Agent Brief's Reddit fetch) and by Claude through the `web-scraping` skill.

## How it works

1. Requests the page with Safari's TLS and HTTP/2 fingerprint (`curl_cffi`).
2. If the answer is a JavaScript bot check (a page with scripts and almost no text), it runs those scripts offline in `happy-dom`, inside a compiled Deno binary with no network or file access, then follows the navigation they trigger with the cookies they set.
3. Optionally (`--allow-preview-agents`, off by default) retries as Slack's or iMessage's link-preview bot.

A page that is still a bot check at the end is an error, never a result.

## Install

Needs Deno (`brew install deno`) and Python 3.

```bash
./install.sh
```

Creates `.venv/`, builds `build/challenge`, and links `~/.local/bin/agent-surf` and `~/.claude/skills/web-scraping`. Safe to rerun; it never replaces a file it didn't create.

## Use

```bash
agent-surf URL                  # page as Markdown
agent-surf --html URL           # final HTML, after any bot check
agent-surf --json URL           # {"url","final_url","title","text","html","layers"}
agent-surf --expect TEXT URL    # fail (exit 3) unless TEXT is on the page
```

Exit codes: 0 real page · 1 other error · 2 blocked (refused, rate-limited, or still a bot check) · 3 loaded but empty, or `--expect` text missing.

Per-site notes, with what worked and when: `sites/`.

## Tests

```bash
.venv/bin/python -I -m unittest discover -s tests -v   # offline
tests/live_smoke.sh                                     # live web
```

## Credits

agent-surf is MIT (`LICENSE`). `src/sharp_fetch.py` and `challenge/` are from [sharp-search](https://github.com/Belluxx/sharp-search) by Belluxx (MIT, `LICENSE-sharp-search`), at commit `0bd6550`. Local changes are marked `# agent-surf:`.
