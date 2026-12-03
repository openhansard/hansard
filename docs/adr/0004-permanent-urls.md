# 0004. Permanent URLs

Researchers and lawyers cite links, and a citation that stops resolving is worse than an ugly one. The scraper rebuilds its tables often. Its numeric primary keys have changed during dedupes and will change again, and a re-parse can renumber the Speeches in a Report. Numeric IDs would give short URLs that break on the next rebuild. A Report URL is built from the SPRS `report_id`, with the trailing `#` stripped and URL-unsafe characters encoded, for example `/reports/written-answer-16079`. SPRS assigns that ID, and it survives every rebuild. Sittings use their date (`/sittings/1993-04-08`). Persons use `/people/{person_id}-{slug}`. The slug is decorative and a wrong slug redirects. The person ID is the one weak link, because the scraper rebuilds the person table from rules and decisions, so person IDs need to stay stable across rebuilds, or a redirect table has to be added when they move. A Speech has no permanent URL of its own. Its link is the Report URL plus `#s{ordinal}`, and the page says that Speech links are best-effort, because no ID for an individual Speech survives a re-parse.

## Amendment, 14 Oct 2026

The report page no longer carries the note about Speech links. Royce replaced the derived-text notice with an "Unofficial transcript" button by the title. Its popover links to the "About the text" section on /coverage, which says a link to a paragraph (such as #s12) can lead to a different paragraph after the archive is rebuilt. The fact is still on the site, one click from every report.

## Amendment, 17 Oct 2026

The "About the text" section on /coverage no longer covers links. Royce cut the main page down to what a lay reader needs. The paragraph link fact moved to the "Citing and linking" section on /coverage/methods, which says that links to a report or a sitting do not change and that a link to one paragraph (such as #s12) can lead to a different paragraph after the archive is updated. The report page's "Unofficial transcript" popover now links to that section, so the fact is still one click from every report.

## Amendment, 18 Oct 2026

A Speech gets a link people can share. A Speech permalink, shown as a quote card in chat apps, is the main thing the site expects people to share. A `#s{ordinal}` fragment cannot do that job. It never reaches the server, so no preview can name the Speech, and after a rebuild it can point at a different paragraph while the quote in the chat stays the same. The Speech link becomes `/reports/{slug}?s={ordinal}&q={anchor}`, where `anchor` is the paragraph's first 8 words, lowercased. On each visit the server checks that paragraph `ordinal` starts with `anchor`. If it does, the server serves that Speech and builds the preview tags from it. If it doesn't, the server looks for the anchor elsewhere in the Report and serves that paragraph with a note that it moved. If the anchor is gone, the server serves the Report with a note saying so, and the preview carries no quote. The quote in a chat card therefore always matches the page behind it, or the card shows no quote. `#s{ordinal}` keeps working for old links and for scrolling. Report, Sitting and Person URLs do not change. A word in the anchor is a run of letters or digits, so punctuation and formatting marks do not count. When more than one paragraph starts with the anchor, the server picks the one nearest `ordinal`, and the lower ordinal on a tie. A link with no `q`, or a `q` with no words, is not checked and opens the Report. The "Citing and linking" section on /coverage/methods describes the checked link.

Note, 14 November 2026. The "Citing and linking" section moved from /coverage/methods to /about/policies, with the same anchor, when the methods page was rewritten for a lay reader.

Note, 15 November 2026. /coverage and /coverage/methods moved to /about/coverage and /about/coverage/methods. The old addresses answer a permanent redirect to the new ones, so a link to either still resolves.

## Amendment, 21 Nov 2026

Two broken forms of a report address made before 2008 now answer a 301 to the report's canonical address, where they answered 404. The first is the address cut short where `%23` was, such as `/reports/00069159-ZZ.00052829-ZZ_1`, which is what a browser asks for when a link's `%23` has turned into `#` (the fragment never reaches the server). It redirects when no report has that slug and exactly one report's slug starts with that text followed by `#`. The second is the double-encoded address, such as `/reports/00069159-ZZ.00052829-ZZ_1%2523id016_19670313_S0004_T00072-bill`, which redirects when the text with `%23` read as `#` is a report's slug. The redirect keeps the query string. A report on the takedown list never redirects, two or more matches stay 404, and an address that already works costs no extra read. The reason is the 20 Nov 2026 AI citation study, where ChatGPT failed to open `%23` addresses it typed, and a link whose `%23` became `#` was broken for everyone. Of the 17,969 `%23` addresses in the sitemaps, 17,912 have a part before `%23` that no other report has, so they redirect; 57 stay 404 (55 have nothing before `%23`, 2 share it with another report). Canonical addresses are unchanged.

Note, 22 November 2026. An address with a trailing slash, such as `/people/` or `/reports/bill-513/`, now answers a 301 to the same address without it, with the query string kept. The server wrote page text and preview tags only for the address without the slash, so on 22 Nov `/people/` served 21 characters of text against 83,215 for `/people`, and an assistant that typed the slash read an empty page. Canonical addresses are unchanged: of the 49,695 addresses in the sitemaps on 22 Nov, only the home page, `/`, ends in a slash, and `/` does not redirect.

## Amendment, 2 Dec 2026

Ministry, portfolio and office pages live at `/ministries/<slug>`, with the slug built from the stored name by `api/utils/ministry_slug.py`. A name that was folded into a later one has a slug that answers its chain head's page, and the app replaces the address with the head's. No id goes in the URL, because ministry ids change on a scraper rebuild.

Note, 2 December 2026. The Methods page merged into Coverage. `/about/coverage/methods` and `/coverage/methods` answer a permanent redirect to `/about/coverage`. A browser keeps the `#` anchor across a redirect whose target has none, and the sections kept their ids, so a link to `#terms`, `#attribution`, `#gaps` or `#annex` still lands on its section.


Note, 2 December 2026. The Coverage and Policies rewrite split "Citing and linking" on /about/policies in two. "Citing the record" keeps the `#citing-and-linking` anchor, and the checked paragraph link is now described under "Linking to a page" (`#linking`).

Note, 3 December 2026. Royce rewrote that section and renamed it "Linking to the site", keeping the `#linking` anchor. It now states the promise and what a reader sees, and no longer describes how the link works. This record, its 18 October 2026 amendment above, is the one place that describes the 8-word check and the limit of older `#s{ordinal}` links.
