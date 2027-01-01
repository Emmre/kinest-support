# Kinest search and AI discoverability

## Strategy

Prioritize discoverable factual HTML, navigable topic pages, accurate product metadata, genuine screenshots, localized landing pages and useful answers to real questions. No hidden keywords, fabricated ratings, unsupported format claims, paid backlink schemes, or AI prompt instructions. The current official App Store link and feature limits stay consistent across the site.

### Crawling and indexing

- Current site: https://emmre.github.io/kinest-support/. The project URL served HTTP 200 on 2026-12-24 for normal and simulated OAI-SearchBot, GPTBot, ChatGPT-User, Googlebot, Bingbot, Claude-SearchBot and PerplexityBot user agents. UA checks establish basic public delivery, not verified bot IP access, indexing or ranking.
- The authoritative robots.txt is https://emmre.github.io/robots.txt, now served by the separate root Pages repository (HTTP 200, Allow: / and project sitemap). Root navigation redirects to the existing project URL. The project-level robots.txt remains a policy reference. Search crawler access is distinct from training consent.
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

- Free ad-free offline video player for iPhone or iPad (compatible MKV, MP4, MOV and M4V; codec/device caveat).
- How to play compatible local MKV, MP4, MOV or M4V files from Files on iPhone.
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

## URL migration and local verification (2026-12-26)

All 15 canonical routes use trailing-slash directory URLs; 14 old .html addresses retain zero-second HTML redirects, canonical links and visible fallback links. GitHub Pages serves these compatibility documents with HTTP 200, not HTTP 301. Retain indefinitely to protect installed-app URLs and bookmarks. Sitemap and internal links only list clean canonical pages. Six genuine localized landings have reciprocal hreflang; guides/support/privacy are English, not falsely marked translated.

Run `python3 scripts/build_site.py` then `python3 scripts/check_site.py` and `python3 scripts/build_site.py --check`. Static checks cover unique metadata, canonical routes, anchors and assets, JSON-LD, six-language hreflang, sitemap, legacy migration, verification files, release metadata and support form. After deployment verify live content, browser rendering and sitemap submissions. Actual indexing is asynchronous.

Additional official migration references:
- https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes
- https://developers.google.com/search/docs/crawling-indexing/301-redirects
- https://developers.google.com/search/docs/specialty/international/localized-versions
- https://www2.bing.com/webmasters/help/Webmaster-Guidelines-30fba23a
- https://schema.org/SoftwareApplication

## Comparison content (2026-12-27)

The English comparisons index and four unique articles target VLC alternatives, free Infuse alternatives, ad-free iPhone players and local iPad video workflows. The articles openly identify Kinest's developer and explicitly distinguish documented feature comparisons from hands-on tests or performance rankings. Cite official app listings and publisher documentation; distinguish free versus paid tiers, acknowledge competing products' real advantages, and retain the actual Kinest codec limits. Use Article, CollectionPage, ItemList and BreadcrumbList with visible content and citations; do not add Review or rating markup for untested competitors. All comparison routes are clean directory URLs with unique title/description, canonical links and generated sitemap and llms.txt entries. No fake translations or hreflang. Keep sources and cited feature availability updated when relevant products change.

- https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://schema.org/Article

## App Store campaign attribution

The App Store Connect campaign generator produced the public kinest-website link. Every website download button uses this single campaign URL via STORE_CAMPAIGN in scripts/build_site.py. Official App Store citations, llms.txt and schema sameAs/downloadUrl remain clean non-campaign URLs. No scripts, cookies, visitor identifiers, external analytics or SDK were added. Review Analytics → Acquisition → Campaigns; Apple displays a campaign after at least five individual Apple Accounts install through it. Campaign reporting is aggregate and does not count every website click or identify individual users.
