# 0008. Pages render on the client

As this decision stands today, pages still render in the browser with React, with no full React server rendering. After the amendments below, the Python server (`api/middleware/page_text.py`) also writes plain HTML into `#root` for crawlers and AI fetchers that run no JavaScript. Since 24 December 2026 a browser's page load gets an empty `#root` instead, so a reader with JavaScript off sees a blank page. The server text covers the home page, reports, sittings, `/sittings?parliament=N`, `/people`, person pages, Acts, `/search` (speech matches and report matches), `/about`, `/about/ai-assistants`, `/about/coverage`, `/about/policies`, and `/about/how-parliament-works`. `/researchers` stays empty while `VITE_RESEARCHERS_FORM_URL` is unset. The ongoing costs are duplicated copy and formatting logic between React and Python, live database reads (`Cache-Control: no-cache`) on most pages a crawler fetches, and higher cost if a person id changes (ADR 0004).

The site is a React app that draws every page in the browser. Originally, the server sent `index.html` with a per-page title, description, Open Graph tags, and canonical link in the head (`api/middleware/frontend.py`) and an empty `<div id="root">`, so page text arrived only after JavaScript loaded and called the API.

The competitor review of 28 October 2026 measured what client-only rendering cost: raw HTML was 2.6 to 2.8 KB with no debate text, and first paint on a throttled phone was 3.9 s on the home page and 2.7 s on a report, against 1.7 to 2.0 s on SPRS and on another independent Hansard site. That site rendered debate pages on the server and had pages indexed, while openhansard.sg (one day old) had none. Full React server rendering was ruled out because a Node renderer would not fit the 0.5 GB container and the Docker build has no database to prerender from.

The review proposed progressive enhancement (writing plain HTML into `#root` from Python for React to replace), but on 28 October 2026 Royce decided against it. Pages stayed client-only, with the server writing only into the head (title, description, Open Graph, canonical, JSON-LD). That avoided maintaining a second copy of page output in Python alongside size caps, takedown checks, and cache rules. The cost was that non-JS crawlers and readers with scripts off received no text, and slow phones waited for JavaScript; Google runs JavaScript before indexing, so it could still read the text. Reopening required measured evidence, such as Search Console showing reports left unindexed because they rendered on the client.

## Amendment, 7 Nov 2026

Royce set a new goal: to rank above that site on Google for searches about a topic, an MP, or a quote. "Measured evidence" became one dated check on 27 November 2026, using the Page indexing report for the report sitemaps and one URL Inspection live test.

If under half of submitted reports were indexed (23,259 of 46,517 on 7 Nov), or the live test showed no speech text, this decision would reopen for report pages only: the server would write title, date, speakers, and speech text as plain HTML for React to replace, passing the same takedown check and keeping Speech canonicals on the Report. If half or more were indexed, the decision would stand even if that site ranked above us, because body text mainly helps indexing; work would then move to external links, with another check three months later.

## Amendment, 9 Nov 2026

Royce replaced the 27 November test. The 9 November 2026 Page indexing report showed about 14,000 pages indexed across all types, 2,983 crawled and not indexed, and 31,890 discovered and never fetched. Of fetched and judged pages, about 82% were indexed, and a URL Inspection live test of `/reports/bill-35` (on the Crawled list) showed the whole page. Because HTML body text cannot affect pages Google has never fetched, counting discovered pages against the site was wrong.

For the 27 November 2026 check, the share became Indexed divided by the sum of Indexed and "Crawled, currently not indexed" (filtered to the report sitemaps, excluding "Discovered, currently not indexed"). Reopening triggers if that share is under 70% or a live test shows no speech text. The rest of the 7 Nov amendment stayed unchanged.

## Amendment, 12 Nov 2026

Royce reopened this decision on 12 November 2026 for report pages, to reach AI readers. ChatGPT's crawler and page reader, like most AI fetchers, run no JavaScript, so the premise that crawlers can read client-rendered text held for Google but not for them. That day curl with OAI-SearchBot, GPTBot, and ChatGPT-User user agents got status 200 and an empty `#root` for `/reports/written-answer-na-25276`, and ChatGPT reported no readable lines.

The server now writes each report's title, sitting date, speaker labels, and paragraphs into `#root` as plain HTML for React to replace. It uses the same service as `GET /api/reports/{slug}`, so the takedown check and ADR 0006's unchanged-text rule apply, Speech links keep their canonical on the Report, and a database failure leaves `#root` empty. The server sends the whole report with no size cap because the HTML is smaller than the API JSON it already serves (`budget-2902` was 183 KB of text against 322 KB of JSON on 12 November). Nothing new is cached (`Cache-Control: no-cache`), so the server reads the report on every request.

Since 14 November 2026, browsers running JavaScript hide this server text (and the text added by later amendments) because it flashed unstyled for about 50 ms on reload before React replaced it. `app/index.html` adds a `js` class to `<html>`, and `app/src/index.css` hides `data-page-text` under that class, so non-JS readers and fetchers that skip CSS still get the text.

The home page also gained a short `#root` block (a summary paragraph plus links to each Parliament's sittings, the latest sittings, and the people list). Later on 12 November 2026 Royce extended server text to `/sittings/{date}` and `/sittings?parliament=N`, using the sitting API services so taken-down reports drop out. The 27 November Google check still runs to measure indexing, no longer to decide whether report pages carry server text.

## Amendment for search, 12 Nov 2026

Later on 12 November 2026 ChatGPT told Royce it could open Open Hansard "but its interactive search results were not available through my browsing interface", and answered from other archives instead. Curl with ChatGPT-User got 200 and an empty `#root` for `/search?q=default+interest` while `/api/search/speeches?q=default+interest` returned 11 KB of JSON. Royce extended server text to `/search`.

On `/search`, the server writes the first page of speech matches into `#root`, opening with one line on archive scope (unofficial, English only, since 1955) so an empty result is clear. It calls the same service as `GET /api/search/speeches`, so the takedown check, three search slots, 10-second timeout, and search counts apply. Busy, timed-out, or refused searches print a one-line notice so an AI does not misread an empty page as zero results; database failure leaves `#root` empty.

The server writes search results only when the request has no `Sec-Fetch-Dest: document` header. Browsers send that header on page loads, whereas curl, ChatGPT's page reader, and most fetchers do not. Without this gate, every browser visit would run the search twice (server and React) against only three slots. `/search` carries `Vary: Sec-Fetch-Dest` alongside `Cache-Control: no-cache` (Cloudflare returned `cf-cache-status: BYPASS` on 12 November), preventing shared caches from mixing browser and fetcher responses.

`robots.txt` keeps `Disallow: /search` for `User-agent: *` so search engines skip `/search`, and adds `Allow: /` groups for `ChatGPT-User`, `Claude-User`, and `Perplexity-User` (on-demand fetchers that do not crawl). The home page text also gained an example search URL (`https://openhansard.sg/search?q=your+words`) and a plain search form.

## Amendment for person pages, paragraph ids, and title matches, 12 Nov 2026

Later on 12 November 2026 Royce extended server text to person pages and the title matches tab, and added paragraph ids to report server text.

On `/people/{id}-{slug}`, the server writes the person's stored name, their memberships as printed, a link to search their speeches, and links to their 20 most recent reports (later widened on 21 November), using the person API services so takedowns apply. Missing persons still return 404 with an empty `#root`, database failures leave `#root` empty, and nothing is cached. Found person pages also carry a schema.org `Person` JSON-LD script with only two fields, stored name and canonical URL, because parties and seats can change within a Parliament and ADR 0004 calls person ids the weak link in the site's URLs.

Each report paragraph in server text carries the `s{ordinal}` id that React assigns, so `#s12` links land on the paragraph without JavaScript. ADR 0004's rebuild limit still applies, and printing checked `?s=12&q=...` links beside each speech was left for a later decision.

When `/search` has `tab=titles` and the React page offers that tab, the server writes the first page of title matches from `GET /api/search/reports` under the same `Sec-Fetch-Dest` gate, slot limit, timeout, counts, and one-line notices.

## Amendment for AI citations, 21 Nov 2026

On 20 November 2026 Royce ran a study of how AI assistants answer questions about Singapore Parliament with and without Open Hansard. In all 20 lawyer conversations, assistants pulled volume and column numbers from another source (a judgment, SPRS, or that site) because our server text omitted both. Page changes following from the study on 21 November 2026 go under this heading.

**Report citations and column markers.** Report server text now includes a citation line under the date (`Singapore Parliamentary Debates, Official Report (20 November 1975) vol 34 at cols 1379 to 1397`, using the Legislative Assembly title for Parliament 0, `at col N` for one column, or a no-columns note when stored columns are absent). The range comes from the report row rather than computed from paragraphs, so a misprinted paragraph column does not corrupt it. Paragraphs print `col. N` whenever the column changes, plus column-note text matching the app's tooltip (ADR 0006) once per run of paragraphs sharing a note. The cost is that marker and note wording now lives in both React (`RowSpeech.tsx`, `TooltipColumnNote.tsx`) and `api/middleware/page_text.py`, and both must stay in sync.

**Sitting report types and speakers.** On 20 November, citizen-5's tier B run cited that site's sitting page to identify questions because ours listed bare titles. Sitting server text now prints each report's type, plus asking members (linked) for questions and the first non-chair speaker as "spoke first" for Bills and motions (because the first speaker of a resumed debate is not always the mover). Because the React sitting page shows the type but not the member, server text says more than the browser view until the app adds it. Names come from two uncached batched reads per request.

**Full person report lists and linked speakers.** Later on 21 November 2026 Royce widened the person page's list and linked speaker labels because no Open Hansard person page appeared in 60 ChatGPT conversations, where that site's MP pages were ChatGPT's route to old debates. Person server text now lists every report of the person, grouped newest-Parliament first with counts (replacing the 12 November 20-report limit), and report server text links every matched speaker label (chair included) to `/people/{id}-{slug}`. On the 21 November copy, Louis Ng's page (1,467 reports) was 278 KB (53 KB gzipped, built in 0.09 s) and the largest, Desmond Lee's, was 446 KB (86 KB gzipped, 0.11 s). Because ADR 0004 notes that person ids are the weak link in our URLs, every added link raises the cost of an id changing.

**About, Coverage, and People index.** Later on 21 November 2026 Royce ruled that `/about`, `/about/coverage`, and `/people` carry server text too. On 20 November, 9 Claude and 2 ChatGPT conversations received only a title from these pages, and citizen-3's Claude runs reported that our pages did not say who runs the site (which About's last line states). `/about` and `/about/coverage` now print the React copy word for word (Coverage reads its counts from the cached coverage service), and `/people` lists every person with links, Parliament, constituency, party, and "Sitting MP" marks. The contact address uses runtime `CONTACT_EMAIL` (since `VITE_CONTACT_EMAIL` is build-time only), omitting those lines when unset. The costs are maintaining About and Coverage copy in both React and Python, and building `/people` (119,580 bytes, 17,449 gzipped on 21 November) on every request even for browsers that hide it. `/researchers` stays empty because `.do/app.yaml` leaves `VITE_RESEARCHERS_FORM_URL` empty and the live bundle redirects it to the home page.

**Act timelines.** Later on 21 November 2026 Royce ruled that a found `/acts/{sso_code}` carries the Act's timeline. On 20 November, lawyer-1 and lawyer-3 needed later amendment Bill debates, and `/acts/PHA2014` returned only a title. Found `/acts/{sso_code}` pages now print the Act's title, SSO link, debate search link (when any entry has a debate), and every event of the default timeline newest first (readings, entries with Original and backdated notes, and Select Committee reports linked to Parliament's PDF), passing the takedown check via `services/act.py`. The costs are duplicating `actTimeline.ts` rules in `api/middleware/page_text.py` and reading the Act on every request (28 KB and about 0.15 s for the Misuse of Drugs Act on 21 November).

## Amendment, 2 December 2026

Royce extended server text (and a sitemap entry) to `/about/policies`, which holds the takedown promise, corrections route, and privacy statement, because non-JS fetchers saw an empty root there. It prints the page copy word for word using runtime `CONTACT_EMAIL` and `GOATCOUNTER_SITE_URL`, and leaves out the `/researchers` link for the reason given on 21 November.

Later on 2 December 2026 Royce extended server text to `/about/how-parliament-works`, after a ChatGPT fetch got only its title. It prints the page copy word for word, including its two footnotes and `s`/`q` paragraph links. Both pages carry the same cost as About and Coverage: copy changes must be made in both React and `api/middleware/page_text.py`.

## Amendment, 10 December 2026

When the search page's second tab changed from Title matches to Report matches (ADR 0010, 10 December 2026), server text changed with it. `tab=reports`, and an old `tab=titles` address that has search words, write the first page of report matches from `search_report_matches` (defaulting to relevance sort unless the address names a sort). With no words, `tab=titles` still lists reports from `search_reports`. Speech pages link to `tab=reports` when they have words and to `tab=titles` when they have none.

## Amendment, 12 December 2026

Royce extended server text and a sitemap entry to `/about/ai-assistants`, because AI assistants and fetchers that run no JavaScript are the readers most likely to fetch its connection address and setup steps directly. It prints the page copy word for word from `_get_ai_assistants_html` in `api/middleware/page_text.py` (building the MCP address from `SITE_URL` plus `/api/mcp`, or `/api/mcp` when unset) and reads no database. Like About, Coverage, Policies, and How Parliament works, copy changes must be made in both React and `api/middleware/page_text.py`.

## Amendment, 19 December 2026

The lines above that say a failed database read leaves `#root` empty (reports, search, people) described an answer of 200. That holds now only for a browser. Royce ruled on 19 December 2026 that a page whose preview read or page text read fails with a database error other than a bad value (`DataError`) answers 503 to a request without `Sec-Fetch-Dest: document`, with the app page, the default preview tags and an empty `#root`. A `DataError` answers 404 when the preview read hits it, and leaves `#root` empty with the page's own status when the page text read does. Crawlers, AI fetchers and link previews send no such header, and a 5xx tells Google to slow its crawl and keep the indexed page for a while, where a 200 with an empty page and the home page's canonical link reads as a soft 404. A request with the header, which browsers send on a page load, keeps the 200 and the empty `#root`, because DigitalOcean's edge replaces an origin 503 with its own bare page and the reader would lose the app, which can still draw what the API's response cache holds. Every page now carries `Vary: Sec-Fetch-Dest`, because any page's status can depend on it. The `/api/...` answers stay 500 while the database is down.

## Amendment, 20 December 2026

Royce added two links to the home page text on 20 December 2026, to `/about/ai-assistants` and `/api/docs`, with the labels About uses. The AI citation rerun that day found that About's server text named the API but the home page's and Coverage's did not, and an assistant reads the home page first. The React home page shows neither link.

## Amendment, 23 December 2026

Royce extended server text to `/acts` and added three links to the home page text, to `/acts`, `/ministries` and `/organisations`. A report ChatGPT wrote about the site described the home page's server text as the home page and never mentioned Ministries or Organisations, which that text did not link. `/acts` was an empty page to a reader that runs no JavaScript. It now lists every Act as a link in the page's own two groups, Current and Repealed, with the code beside a title that two Acts share. The cost is reading the whole Acts list on every request. The React pages are unchanged.

## Amendment, 24 December 2026

Royce ruled that a browser's page load no longer gets server text on any page, as `/search` has done since 12 November. This reverses the 2 December ruling that kept the text for readers with JavaScript off. The server read the whole page from the database on every visit, and the browser hid it until React drew the page from the API. On 24 December the wait for the first byte was 0.6 to 0.8 s on the Health ministry page and 0.5 to 0.7 s on the busiest member's page, against about 0.05 s on a ministry page with no questions.

A request counts as a browser's when it has `Sec-Fetch-Dest: document` and its user agent names no crawler. The user agent matters because some crawlers send that header: Bingbot, Applebot and PerplexityBot on some requests, and MistralAI-User. A crawler that names itself writes `compatible;` or a `+http` address in its user agent, and current browsers write neither, so `utils/crawler.py` looks for those two marks and keeps no list of names. The same check now decides who gets a 503 when the database fails, which the 19 December amendment decided by the header alone. Pages carry `Vary: Sec-Fetch-Dest, User-Agent`.

The cost is a blank page for a reader with JavaScript off, and for a fetcher that runs no JavaScript while sending a browser's header and user agent. GOV.UK measured JavaScript off or unsupported at 0.2% of visits in 2013. The `data-page-text` rule in `app/src/index.css` stays, because an older browser that sends no `Sec-Fetch-Dest` still gets the text.
