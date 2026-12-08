# X (Twitter)

Last tested: 2026-12-06.

| What | Works | Notes |
|---|---|---|
| Search page `x.com/search?q=...` | No | `agent-surf` exit 2: "still a bot check after the solver". Search needs a login anyway. |
| Nitter (`nitter.net/search`) | No | Loads (exit 0), but only a notice: X sent cease-and-desist letters (Aug and Sep 2026) and the instance no longer serves tweets. |
| Search engine with `site:x.com` | Yes | WebSearch returns post titles with the first ~280 characters, and X Articles by URL. Enough to find authors and threads; full thread text is often missing. |

Not tried: logged-in Playwright. Don't: a scripted session on a real account risks a lock (a r/ClaudeCode user reported X locking theirs after agent-driven searches, Nov 2026).
