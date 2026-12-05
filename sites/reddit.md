# Reddit

Last tested: 2026-12-04.

| What | Works | Notes |
|---|---|---|
| Thread (post body + comments) | `agent-surf --html --expect <post id> <thread url>` | Safari fingerprint gets a `js_challenge` page, and the solver passes it in under 1 s. The final HTML has `shreddit-post [slot="text-body"]`, about 30 `shreddit-comment[depth="0"]` and about 25 `[slot="comment"]` per thread. |
| Subreddit top/day listing | Playwright with scrolling (Agent Brief `scripts/reddit.js`) | agent-surf gets only about 6 posts per page (the rest load on scroll). Arctic Shift lists every post but with early scores. |
| `.json` endpoints (`/top.json`, `/comments/<id>.json`) | No | 403 with every fingerprint. `old.reddit.com/.../top.json` returns a login page, not JSON. |
| Plain curl or Python requests | No | `js_challenge` page (about 8 KB, HTTP 200) |
| Comments endpoint `/svc/shreddit/comments/r/<sub>/t3_<id>` | Only as Slackbot (`--allow-preview-agents`) | 403 with the Safari fingerprint |
| Share links `/r/<sub>/s/<code>` | Follow the redirect first | They redirect to the real `/comments/<id>/` URL |

Reddit's API needs approval, so the methods above are the options. Keep volume low.
