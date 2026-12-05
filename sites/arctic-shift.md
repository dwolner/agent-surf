# Arctic Shift (Reddit archive)

Last tested: 2026-12-04. Base: `https://arctic-shift.photon-reddit.com/api`. No key, plain HTTP, and nothing is sent to reddit.com.

| Endpoint | Use |
|---|---|
| `/posts/search?subreddit=<sub>&after=<unix>&limit=100&fields=id,title,score,num_comments,created_utc` | Recent posts in a subreddit (it returned 100 for r/ClaudeCode over 24 hours) |
| `/posts/ids?ids=<id>[,<id>]&fields=title,selftext,score` | Full post body by ID |
| `/comments/tree?link_id=<id>&limit=50` | Comment tree for a post |

Caveats:
- Posts show up within minutes, but **scores are captured soon after posting and lag** Reddit's (78 vs 130 on the same post). Don't use it to rank "top of the day".
- Community-run (it backs the Photon app). Be gentle with it, and expect occasional downtime.
