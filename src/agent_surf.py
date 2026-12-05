"""agent-surf: fetch a page from a site that may block bots. See README.md.

Exit codes: 0 real page, 1 other error, 2 blocked (refused, rate-limited, or still a bot check),
3 loaded but empty or --expect text missing.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sharp_fetch  # noqa: E402

OK, ERROR, BLOCKED, EMPTY = 0, 1, 2, 3


def parse(argv):
    p = argparse.ArgumentParser(prog="agent-surf", description="Fetch a page from a site that may block bots.")
    out = p.add_mutually_exclusive_group()
    out.add_argument("--html", action="store_true", help="print the final HTML instead of Markdown")
    out.add_argument("--json", action="store_true", help="print url, final_url, title, text, html and layers as JSON")
    p.add_argument("--expect", metavar="TEXT", help="exit 3 unless TEXT appears on the page")
    p.add_argument("--allow-preview-agents", action="store_true",
                   help="if blocked, retry as Slack's or iMessage's link-preview bot (ask the user first)")
    p.add_argument("url")
    return p.parse_args(argv)


def main(argv=None):
    args = parse(sys.argv[1:] if argv is None else argv)
    try:
        page = sharp_fetch.fetch(args.url, allow_agents=args.allow_preview_agents)
    except sharp_fetch.Blocked as error:
        print(f"agent-surf: blocked: {error}", file=sys.stderr)
        return BLOCKED
    except sharp_fetch.Unreadable as error:
        print(f"agent-surf: {error}", file=sys.stderr)
        return ERROR
    if not page["text"].strip():
        print("agent-surf: the page loaded but has no text", file=sys.stderr)
        return EMPTY
    if args.expect and args.expect not in page["html"] and args.expect not in page["text"]:
        print(f"agent-surf: expected text not on the page: {args.expect!r}", file=sys.stderr)
        return EMPTY
    if args.json:
        json.dump({"url": args.url, **page}, sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")
    elif args.html:
        sys.stdout.write(page["html"])
    else:
        sys.stdout.write(page["text"] + "\n")
    return OK


if __name__ == "__main__":
    sys.exit(main())
