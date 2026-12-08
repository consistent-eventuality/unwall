# Backlog

Read this before proposing features. **Next** is the current plan, **Parked** is for later, and **Decided against** records ideas already rejected and why.

## Next

1. **First real test.**
   - Buy a real domain and run `scripts/setup_host.py`.
   - Verify the domain in Bing Webmaster Tools and Google Search Console.
   - Recruit 3–5 small local creators whose videos name specific places.
2. **Hold some videos back.** Publish half of each creator's videos, chosen at random, and keep the rest unpublished but tracked. Compare citations between the two groups.
3. **Local details on every page.**
   - Place name, neighborhood, address or map link, the dish or item, price, date visited, and what it's good for.
   - The matching structured data (`Restaurant` / `LocalBusiness` with `Review`).
4. **Creator hub pages** at `/c/<creator>/`. List every answer by that creator, with `Person` structured data linking to their Instagram and TikTok. Each answer links up to its hub.
5. **Better default questions to track.** Suggest local phrasings ("best X in [neighborhood]") and a "find me a video of…" version for each page.
6. **Check the consumer apps by hand.** Ask a fixed set of questions in the ChatGPT, Claude, and Perplexity apps and compare with what the API checks show.
7. **Local sample videos** to replace the how-to samples.

## Parked

- **Hosted service.** Accounts, a database, storage that deletes videos after processing, and a job queue. Build it after the creator test shows citations.
- **Connecting Instagram or TikTok accounts.** This would bring in post links and verified stats instead of typed ones, and prove the creator owns the post. Instagram's API can provide the video file in many cases. TikTok's can't, so uploads stay.
- **"As featured by" on the business's own site.** The restaurant or shop adds the creator's recommendation, credited and linked to the post, to its own website. Test it by showing one business a mockup first.
- **Who pays.** Possibly businesses and local tourism groups, since they benefit from discovery. Possibly licensing credited creator content to AI companies, which is far off.
- **Index checks.** Each week, check whether pages appear in Brave, Exa, and Perplexity search, to see where pages drop out between publishing and citation.
- **Consumer-app cross-check.** Rent a tool such as Peec AI for a month rather than building one.
- **Creator-owned domains.** Let creators move their pages to their own domain later, with permanent redirects.
- **General how-to videos.** Not the starting focus. Revisit after the local test.

## Decided against

- **Posting reviews to Google or Yelp from creators' videos.** Both prohibit AI-written or incentivized reviews, and the credit would stay on their platform instead of going to the creator.
- **Different pages for bots and people, or sending people straight to the post.** That's cloaking, which search engines penalize, and it breaks citations because AI fetchers can't read Instagram.
- **Building more measurement.** No dashboards, share-of-voice tracking, or competitor tracking. Measurement is proof for the pages, not the product. Rent a tool if more is needed.
- **A separate domain per creator for the test.** New small domains get crawled slowly. One shared domain with a section per creator builds a track record faster.
- **A full website builder.** That market is crowded, and creators without websites don't want one to maintain.
- **Scraping posts creators haven't opted in.** Creators supply and approve their own videos.
