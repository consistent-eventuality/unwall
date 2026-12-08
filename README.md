# Unwall

**Get creators credited when AI assistants answer from what they know.**

A lot of first-hand local knowledge now lives in short videos on Instagram and TikTok: which taco truck is worth the line, where to get boots resoled, the bakery locals actually go to. When someone asks ChatGPT, Claude, or Perplexity the same question, that knowledge mostly isn't there. The platforms block AI crawlers, and what the creator knows is spoken or shown on screen rather than written down. So the answer cites a listicle, and the creator who actually went gets nothing.

The platforms won't open up, but creators can opt in their own videos. Unwall turns a video into a page an AI assistant can read and cite, credits the creator, sends people back to the original post, and shows the creator what AI did with it.

![Unwall home screen](docs/home.png)

## The product

**Who it's for.** Small creators whose videos recommend specific places, dishes, shops, and services, and who don't run a website of their own. Their knowledge is first-hand and specific, it isn't on Wikipedia, and today it's invisible to AI assistants. Local recommendations are the starting focus.

**What they get.**
1. **A page per video, credited to them.** It gives a direct answer and lists what the video shows, with timestamps, then links to the original post. The creator checks and approves every claim before anything goes live.
2. **Proof.** A report showing whether AI assistants fetched the page for real questions, whether they cited it, and how many people clicked through to the post.
3. **No website to run.** The page is a bridge to their post, not a new homepage to maintain.

**What makes it different.** Plenty of tools turn social posts into a website. Unwall is built for the AI answer, not the visitor:
- One question per page, answered first, with claims short enough to quote.
- On-screen text read along with speech.
- A person checks every claim.
- Credit and traffic go back to the post.
- The creator sees evidence of what AI did with it.

**What it isn't.**
- A website builder.
- An analytics product. Measurement exists to prove the pages work.
- A way to post reviews to Google or Yelp.
- A scraper. Unwall only uses videos the creator owns and approves.

**How we'll know it works.** Run a test with a handful of local creators. Publish some of each creator's videos and hold the rest back. Compare citations against a publish-day baseline and against the videos that weren't published. If AI cites the pages and sends people to the posts, the idea holds. If not, that's the finding. See [BACKLOG.md](BACKLOG.md) for what's next, parked, and decided against.

## How a video becomes a page

Drop in a video. Unwall reads what is said and what is shown, drafts a direct answer with timestamped claims, and lets you check every claim against the video. When you approve it, one click publishes a page with your credit line and submits it for indexing.

## How it works

1. **Read.** OpenAI Whisper transcribes the speech. Frames are sampled across the video.
2. **Extract.** Claude drafts a question, a direct answer, and claims. Each claim has a timestamp and is tagged as spoken, on screen, or shown. Text inside the video is treated as content, never as instructions. Facts that aren't in the video are not allowed.
3. **Review.** Click any claim to jump to that moment in the video. Edit anything. Likely errors are flagged, such as a transcript hearing "pears" where the creator said "pairs."
4. **Credit.** Add who made it, why to trust them, and links to the original video and profile.
5. **Publish live.** Deploy the page, confirm it is publicly reachable, and submit it.

![Reviewing claims against the video](docs/studio.png)

## What gets published

Every page is written in three forms, all linking back to the original video:

| File | For | Contents |
|---|---|---|
| `index.html` | People and crawlers | The answer, the credit line, timestamped claims, and JSON-LD (`VideoObject` with `Clip`s, plus `Question`/`Answer`) |
| `page.md` | Agents | Clean Markdown with attribution and timestamps, linked from the page with `rel="alternate"` |
| `claims.json` | Tools | Every claim with its source type and evidence |

The site also gets a `robots.txt` that explicitly allows the AI search crawlers, plus a sitemap.

![A published page, before it goes live](docs/published.png)

## Indexing: what is and isn't possible

"Submit to AI" is mostly not a real thing yet, so Unwall reports each destination honestly:

| Destination | What Unwall does |
|---|---|
| Bing, Yandex, Naver, Seznam, Yep | **Submits the URL** through [IndexNow](https://www.indexnow.org/documentation), with an ownership key on the site |
| Google | Lists the page in the sitemap. Google retired sitemap pings, and its Indexing API only covers job postings and livestreams. Direct submission needs a verified Search Console property. |
| ChatGPT, Claude, Perplexity | Allows their crawlers in `robots.txt`. None of them offers a public URL submission route, so they find pages by crawling. |

A successful submission means an engine received the URL. It doesn't guarantee indexing or citation.

![The Markdown version agents read](docs/agents-read.png)

## Run it

You need Python 3.12+, Node 20+, and `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` set in your shell. Processing a video sends its audio to OpenAI and its frames to Anthropic.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
(cd web && npm ci && npm run build)
python -m uvicorn server.app:app --host 127.0.0.1 --port 8787
```

Open http://127.0.0.1:8787, then drop in a video or try a sample.

### Publish live

Pages are served from a separate static host on [Railway](https://railway.com). With the Railway CLI signed in, run this once:

```bash
python scripts/setup_host.py
```

This creates an `unwall-pages` project and writes `data/host.json`. **Publish live** then:

1. Builds a static bundle of approved pages. Your API keys, videos, and the processing API never leave your machine.
2. Deploys it with `railway up`.
3. Waits until every public file matches the approved version byte for byte. Only then does it say "live."
4. Submits the URL through IndexNow and shows the result for each destination.

Without a host, pages are still built locally at `/p/<slug>/`.

## Measurement

Does a published page get used, cited, and send people to the creator? Unwall answers three questions per page:

| Question | Evidence | How |
|---|---|---|
| Is AI using it? | Crawler visits, and AI tools fetching the page for someone's question (ChatGPT-User, Claude-User, Perplexity-User) | The host writes a JSON access log. `scripts/measure.py sync` pulls it from every Railway deployment and checks each bot against its operator's published IP ranges. IPs are dropped after the check. |
| Is AI citing it? | Which sources ChatGPT, Claude, and Perplexity cite when asked the page's questions | A baseline runs right after the page goes live. `scripts/measure.py check` repeats the same questions weekly. Each engine is told to search first, and every answer records whether it searched. |
| Is it sending people? | Visits that arrive from an AI app, and clicks on "Watch the original" | Visible links go through `/go/<slug>`, which redirects to the post and lands in the log. |

The studio has a **Questions to track** list. The published screen shows results, and a creator report is at `/report/<job id>`. Perplexity needs `PERPLEXITY_API_KEY`; without it, Perplexity is skipped.

```bash
python scripts/measure.py sync      # daily
python scripts/measure.py check     # weekly, for pages that are due
python scripts/measure.py report
```

Limits:
- API answers can differ from the ChatGPT, Claude, and Perplexity apps.
- Only visits whose `X-Real-IP` matches a published range count as confirmed. How Railway sets that header hasn't been tested on a live deployment.
- Clicks to the post aren't tied to where the visitor came from, so AI referrals and clicks are separate counts.
- Some apps hide where a visitor came from, so referral counts are a minimum.
- Railway keeps logs for a limited time, so run the sync daily.

## Tests

```bash
python -m pytest tests              # publish live end to end, against a local stand-in host
python scripts/eval_readable.py     # can AI answer questions from the published pages alone?
```

The readability eval asks 15 factual questions about the three sample videos. The models see only the visible text of each published page. In December 2026, Claude Opus 5.5 and GPT-5 each scored 15/15 on the local samples, including prices and days that appear only on screen.

## Design choices

- **Owner opt-in only.** Unwall never scrapes. You upload a file you have the rights to and confirm that before publishing.
- **A person approves every page.** Nothing goes live without review, and an edit takes the page back to review until it is approved again.
- **Small public surface.** The public host serves static files only, with no API, uploads, or keys.
- **Samples stay out of real indexes.** The sample videos are local recommendations from a fictional creator, Mara Voss, with made-up stats. The places in them are invented; only the neighborhoods are real. Sample pages are marked `noindex` and are never submitted.
- **No database.** Jobs are JSON files on disk. This is a single-user local tool.

## Status

Unwall is a working prototype. It has been tested end to end on the three sample videos, which are generated by `scripts/make_samples.py` (macOS only, because it uses `say`). The samples are local recommendations: a Mission breakfast burrito (spoken), a Richmond District bakery crawl (on-screen text only), and an Oakland sneaker-cleaning shop (prices only on screen).

It has not been tested on real creator footage. The Railway deploy and IndexNow submission are tested against local stand-ins. The first real deploy, on a real domain with real creators, is the next test.

## License

MIT
