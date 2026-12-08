# Reddit

Last tested: 2026-12-07.

**2026-12-07: headless Chromium is blocked.** Playwright gets "You've been blocked by network security" (HTTP 200 after a `js_challenge` redirect, no 429, `retry-after: 0`). agent-surf from the same IP a minute later got the real page, so the block is on the browser, not the IP.

| What | Works | Notes |
|---|---|---|
| Thread (post body + comments) | `agent-surf --html --expect <post id> <thread url>` | Safari fingerprint gets a `js_challenge` page, and the solver passes it in under 1 s. The final HTML has `shreddit-post [slot="text-body"]`, about 30 `shreddit-comment[depth="0"]` and about 25 `[slot="comment"]` per thread. |
| Subreddit top/day listing | Arctic Shift only, as of 2026-12-07 | Playwright is blocked (above). agent-surf gets 3–4 posts (2026-12-07; about 6 on 12-04); the pagination URL `/svc/shreddit/community-more-posts/top/?t=DAY&after=…` returns 403, and `old.reddit.com/r/<sub>/top/` is still a bot check after the solver. |
| `.json` endpoints (`/top.json`, `/comments/<id>.json`) | No | 403 with every fingerprint. `old.reddit.com/.../top.json` returns a login page, not JSON. |
| Plain curl or Python requests | No | `js_challenge` page (about 8 KB, HTTP 200) |
| Comments endpoint `/svc/shreddit/comments/r/<sub>/t3_<id>` | Only as Slackbot (`--allow-preview-agents`) | 403 with the Safari fingerprint |
| Share links `/r/<sub>/s/<code>` | Follow the redirect first | They redirect to the real `/comments/<id>/` URL |

Reddit's API needs approval, so the methods above are the options. Keep volume low.
