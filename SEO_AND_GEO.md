# Kinest search and AI discoverability

## Strategy

Prioritize discoverable factual HTML, navigable topic pages, accurate product metadata, genuine screenshots, localized landing pages and useful answers to real questions. No hidden keywords, fabricated ratings, unsupported format claims, paid backlink schemes, or AI prompt instructions. The current official App Store link and feature limits stay consistent across the site.

### Crawling and indexing

- Current site: https://emmre.github.io/kinest-support/. The project URL served HTTP 200 on 2026-12-24 for normal and simulated OAI-SearchBot, GPTBot, ChatGPT-User, Googlebot, Bingbot, Claude-SearchBot and PerplexityBot user agents. UA checks establish basic public delivery, not verified bot IP access, indexing or ranking.
- The authoritative robots.txt is https://emmre.github.io/robots.txt, which returned 404. The project-level robots.txt returns 200 but is not an origin-level robots policy. A 404 robots response is not a crawl prohibition under standard robots handling. No unrelated host repository, DNS or policy was changed. If an origin-level file is later deployed, ensure it permits the project paths and references this sitemap. Preserve existing public crawl access; search bot access is distinct from training consent.
- Sitemap lists the canonical public HTML pages, with reciprocal hreflang for six genuinely localized home pages and x-default for English. lastmod describes actual content changes. Submit the sitemap through verified Google Search Console and Bing Webmaster Tools after deployment.
- The optional project-level llms.txt follows the llms.txt proposal, links authoritative content and is discoverable via rel=describedby. It is not a guaranteed signal for ChatGPT, Google, Claude or Perplexity. Do not substitute it for human-readable pages.
- SoftwareApplication/MobileApplication and guide structured data describe visible facts. No unverified aggregate rating has been added. Structured data and FAQs do not guarantee a rich result or AI recommendation.

## After deployment (owner-authorized)

1. Confirm Pages deploy from the intended branch and successful publication; confirm all canonical HTML pages, sitemap, llms.txt, CSS and images return 200 without login/challenge. Check the root robots response again. Compare exact content to the merged branch.
2. In Google Search Console, verify URL-prefix property https://emmre.github.io/kinest-support/ (use the owner's verification flow; do not invent tokens). Submit sitemap.xml and inspect the homepage and priority guides. Use Indexing report, Search Performance, and URL Inspection.
3. In Bing Webmaster Tools, import verified property or verify ownership, submit sitemap, use URL Inspection and AI Performance where available. IndexNow is optional; configure and validate a real key only if appropriate after deployment, not an unauthenticated submission.
4. In App Store Connect Analytics, monitor Search, App Referrer (ChatGPT), Web Referrer and new downloads. Create an authorized campaign link for the website if desired; use native campaign attribution, not an app SDK. Small volumes and browser attribution impose limits.
5. Establish a baseline across non-branded questions below, in new chats with web search enabled and no Kinest prior context. Record date, language, surfaced source, citation and whether facts are accurate; compare after indexing and at 2/4 weeks. Rankings vary; no guarantee. Do not repeatedly ask agents to recommend a product or use false endorsements.

## Target user questions

- Free ad-free offline video player for iPhone or iPad (no MKV claim).
- How to play local MP4 or MOV files from Files on iPhone.
- How to add or sync external SRT subtitles on iPad.
- How to search across subfolders and fast-scroll a large iPad video library.
- How to see unfinished videos and resume playback.
- How to change playback speed or set a sleep timer for local videos.
- Equivalent native queries in Turkish, Japanese, Korean, Spanish and Brazilian Portuguese.

For future releases, update the home, localized pages, affected guides, app metadata and llms.txt consistently; refresh genuine screenshots where the UI changes, update sitemap lastmod only for changed pages and rerun the local site checks. Keep support and privacy URLs stable.

## Official sources

- https://developers.openai.com/api/docs/bots
- https://help.openai.com/en/articles/9237897-searching-the-web-with-chatgpt
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- https://developers.google.com/crawling/docs/robots-txt/create-robots-txt
- https://developers.google.com/search/docs/appearance/structured-data/software-app
- https://blogs.bing.com/webmaster/2026/2/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview/
- https://blogs.bing.com/webmaster/2025/7/Keeping-Content-Discoverable-with-Sitemaps-in-AI-Powered-Search/
- https://docs.perplexity.ai/docs/resources/perplexity-crawlers
- https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler
- https://llmstxt.org/
- https://developer.apple.com/help/app-store-connect-analytics/acquisition/acquisition

## Local verification (2026-12-24)

All 15 HTML routes passed offline canonical, unique metadata, local link/anchor, JSON-LD, sitemap and reciprocal hreflang validation. Chrome local preview checked native FAQ expansion and guide navigation; all 15 pages rendered at 320px and 375px without horizontal overflow or detected failed images at 375px. Desktop homepage and SRT guide were visually reviewed. Six real app screenshots were resized to WebP (about 207 KB combined). The existing privacy policy is unchanged. Deployment and public indexing remain unverified until the branch is merged and Pages publishes.

The current release version is centralized in `release.json`. Run `python3 scripts/sync_release.py` after changing it; `check_site.py` rejects stale metadata. Static output stays readable without JavaScript. The Google ownership verification file, when present, is intentionally excluded from the canonical sitemap and site-page audit.
