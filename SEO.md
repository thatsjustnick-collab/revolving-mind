# SEO and GEO playbook

How revolvingmindmedia.com stays visible in Google and in AI assistants (ChatGPT, Gemini, Claude, Perplexity, Google AI Overviews). The scheduled tasks follow this file. SEO is search engine optimization. GEO (generative engine optimization) is about getting the site read, trusted, and cited by AI assistants.

## Cadence

| How often | What runs | Why this often |
|---|---|---|
| Every Monday | Weekly blog task: a new post, then a link to it from 1 or 2 older related posts | Search engines and AI assistants favor sites that publish steadily. Internal links help new posts get found and indexed. |
| Monthly (3rd of the month) | SEO and GEO check-up: audit, safe fixes, refresh of aging posts, AI visibility check, report | Search results and AI answers shift month to month. Monthly is often enough to catch problems early, without changing pages so much that rankings never settle. |
| Quarterly (January, April, July, October) | Monthly check-up plus a deep review: search demand, competitor gaps, page content, next 12 weeks of blog topics | Page-level changes need about 6 to 12 weeks to show results, so bigger changes are judged once a quarter. |

## What the automation may change on its own

- Titles, meta descriptions, keywords, alt text, headings structure, and structured data (schema) that are missing, broken, duplicated, or the wrong length.
- Broken internal links, sitemap, robots.txt, llms.txt, RSS.
- Internal links between blog posts (natural, in-sentence, no more than 2 added per post per run).
- Blog post refreshes: replace a statistic with a newer figure from a source opened that day, add a FAQ that people search, fix outdated facts. Set the post's `updated` date and add the new source to its Sources list.
- New FAQ entries on service pages only when they describe what is already on the site (no new claims).
- `PAGE_UPDATED` dates in `src/build.py` for any page whose content changed.

## What it must not change (propose in the report instead)

- Prices, packages, turnaround times, guarantees, or any claim about results.
- Legal pages (Terms of Use, Privacy Policy) and the disclaimers.
- Brand: logo, colors, fonts, navigation, page design, the home page hero headline.
- Anything that names a client, a person, or a competitor.
- Deleting pages or posts, or changing a URL (a URL change loses its search history).

## Writing rules

Everything in EDITORIAL.md applies: educational, not advice, no em-dashes, every fact from a source opened that day, "Revolving Mind Media" in full.

## Monthly rankings report

Real ranking data comes from a connected SEO data source. Each monthly run uses the best one available, in this order, and says in the report which it used:

1. **Google Search Console** (through a connector such as Windsor.ai or Supermetrics): Google's own numbers. For the last 28 days and the 28 days before: clicks, impressions, click-through rate, and average position for the site, for the top 25 queries, and for every page. This is the main report.
2. **Ahrefs or Semrush**: tracked keyword positions in the United States and the Dallas area, keywords the site ranks for, and which competitors outrank it. Ahrefs Brand Radar also shows how often AI assistants mention Revolving Mind Media.
3. **No connector**: the AI visibility check below only, labeled clearly as a proxy, not real rankings.

The report includes:
- A summary table: clicks, impressions, average position, and pages indexed, this month against last month.
- Top 25 queries with position and change, marking any query that moved 3 or more places.
- Pages that gained or lost the most, and pages with impressions but no clicks (titles or descriptions to improve).
- Queries on page 2 (positions 11 to 20), which are the closest to page 1 and the best targets for the next fixes or blog posts.
- What was changed this month because of the data.

Numbers are appended to `reports/seo/rankings.csv` (`month,source,query_or_page,clicks,impressions,ctr,position`) so trends can be charted over time. A new site often shows few impressions for its first 2 to 3 months while Google indexes it; that is expected.

## AI visibility check (monthly)

Run each query below with web search and record whether revolvingmindmedia.com appears in the results and at what position. Results from web search are a proxy: AI assistants that search the web draw on the same indexes, so a page that is not found here is unlikely to be cited by them. Append one row per query to `reports/seo/visibility.csv` (`date,query,found,position,top_result`).

1. Revolving Mind Media
2. Revolving Mind Media Dallas
3. AI marketing agency Dallas
4. boutique marketing agency Dallas
5. Dallas website design agency fixed pricing
6. marketing agency for athletes Dallas NIL
7. customer journey strategy agency Dallas
8. how AI assistants decide which businesses to mention
9. Dallas UX design agency
10. AI receptionist setup agency Texas

In the quarterly review, replace up to 3 queries that are no longer useful and add newer ones, noting why in the report.

## Report delivery

Each run saves `reports/seo/YYYY-MM.md`: audit results, what was fixed, posts refreshed, the visibility table compared with last month, and proposals that need Nick's approval. Quarterly reports add the deep review.

## Done once by Nick (needs his login, the automation cannot do these)

- Google Search Console: verify the domain and submit `https://revolvingmindmedia.com/sitemap.xml`. https://search.google.com/search-console
- Bing Webmaster Tools: import from Search Console. Bing's index feeds ChatGPT search and Copilot. https://www.bing.com/webmasters
- Google Business Profile: complete every field and use the same name, email, and website as the site. https://business.google.com
