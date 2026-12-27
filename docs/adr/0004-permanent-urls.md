# 0004. Permanent URLs

As this decision stands today, after the amendments below:

- **Reports** use `/reports/{slug}` from SPRS `report_id`; truncated `%23` and double-encoded `%2523` pre-2008 forms 301-redirect where unambiguous.
- **Sittings** use `/sittings/{YYYY-MM-DD}`.
- **People** use `/people/{person_id}-{slug}`; wrong slugs redirect, and merged person ids 301-redirect for page loads via `person_redirect` (a full from-scratch rebuild still renumbers ids).
- **Speeches** use `/reports/{slug}?s={ordinal}&q={anchor}` (checked against the paragraph's first 8 words); `#s{ordinal}` still works best-effort.
- **Ministries, portfolios, and offices** use `/ministries/<slug>` (name-based, no id; folded names resolve to their chain head).
- **Acts** use `/acts/{sso_code}`, staying permanent after repeal.
- **Budgets** use `/budgets/{year}`, and one head of a Budget `/budgets/{year}/head-{letter or number}`. The year is the one the financial year starts in. The head address is lower case (`head-v`, `head-0601`), and an upper-case one redirects to it. Before a refill of the budget rows is committed, whoever runs it compares the years and head numbers before and after, and each one that would disappear gets a redirect first. The dry run does not list them yet. `/budgets` shows the newest Budget.
- **Feeds** use `/people/{person_id}/feed.xml`, `/sittings/feed.xml` and `/ministries/{slug}/feed.xml`; addresses never move, merged person ids and folded ministry names 301-redirect, and withdrawn feeds answer 410 Gone.
- **Trailing slashes** on any path other than `/` 301-redirect to the path without one, keeping the query string.

Researchers and lawyers cite links, and a citation that stops resolving is worse than an ugly one. The scraper rebuilds its tables often: numeric primary keys change during dedupes, and re-parses can renumber Speeches in a Report, so numeric IDs would break on rebuilds.

A Report URL uses the SPRS `report_id`, with the trailing `#` stripped and URL-unsafe characters encoded (for example `/reports/written-answer-16079`), which survives every rebuild. Sittings use their date (`/sittings/1993-04-08`). Persons use `/people/{person_id}-{slug}`, where the slug is decorative and wrong slugs redirect. The person ID is the one weak link because the scraper rebuilds the person table from rules and decisions, so person IDs must stay stable across rebuilds or use a redirect table when they move. Originally, a Speech had no permanent URL: its link was the Report URL plus `#s{ordinal}`, marked best-effort because no Speech ID survives a re-parse.

## Amendment, 14 Oct 2026

The report page dropped its Speech-link note when Royce replaced the derived-text notice with an "Unofficial transcript" button by the title. Its popover linked to "About the text" on `/coverage`, which noted that a paragraph link (such as `#s12`) can shift after a rebuild, keeping the fact one click from every report.

## Amendment, 17 Oct 2026

Royce cut `/coverage` down to what a lay reader needs, moving the link rules to "Citing and linking" on `/coverage/methods` (stating that report and sitting links do not change, while `#s12` paragraph links can shift after updates). The "Unofficial transcript" popover pointed there instead.

## Amendment, 18 Oct 2026

A Speech gets a shareable link. Chat quote cards are the main thing people share, and a `#s{ordinal}` fragment never reaches the server, so no preview can name the Speech and a rebuild can point it at a different paragraph while the chat quote stays unchanged.

The Speech link becomes `/reports/{slug}?s={ordinal}&q={anchor}`, where `anchor` is the paragraph's first 8 words, lowercased. A word is a run of letters or digits, ignoring punctuation and formatting marks. On each visit the server checks whether paragraph `ordinal` starts with `anchor`:

- If it matches, the server serves that Speech and builds preview tags from it.
- If not, the server searches the Report for `anchor` and serves that paragraph with a moved note (picking the nearest `ordinal`, or the lower ordinal on a tie).
- If `anchor` is gone, the server serves the Report with a note saying so and no quote in the preview.

The chat quote therefore matches the page behind it, or shows no quote. A link with no `q`, or a `q` with no words, is unchecked and opens the Report. `#s{ordinal}` keeps working for old links and scrolling; Report, Sitting, and Person URLs are unchanged. "Citing and linking" on `/coverage/methods` described the checked link.

Note, 14 November 2026. "Citing and linking" moved from `/coverage/methods` to `/about/policies`, keeping its anchor, during the lay-reader rewrite.

Note, 15 November 2026. `/coverage` and `/coverage/methods` moved to `/about/coverage` and `/about/coverage/methods`, with permanent redirects from the old paths.

## Amendment, 21 Nov 2026

Two broken forms of a pre-2008 report address now 301-redirect to the canonical address instead of returning 404. In the 20 Nov 2026 AI citation study, ChatGPT failed to open `%23` addresses it typed, and links whose `%23` became `#` broke for everyone.

1. **Truncated at `%23`.** Such as `/reports/00069159-ZZ.00052829-ZZ_1` (when `%23` becomes a browser fragment `#`). Redirects when no report has that slug and exactly one report's slug starts with that prefix followed by `#`.
2. **Double-encoded.** Such as `/reports/00069159-ZZ.00052829-ZZ_1%2523id016_19670313_S0004_T00072-bill`. Redirects when replacing `%23` with `#` matches a report's slug.

Redirects keep the query string, never fire for taken-down reports, leave ambiguous matches as 404, and add no read for working URLs. Of 17,969 `%23` sitemap addresses, 17,912 have a unique prefix and redirect; 57 stay 404 (55 have nothing before `%23`, and 2 share their prefix with another report). Canonical addresses are unchanged.

Note, 22 November 2026. Any path other than `/` with a trailing slash (such as `/people/` or `/reports/bill-513/`) now 301-redirects to the path without it, keeping the query string. Previously the server wrote page text and preview tags only without the slash, so on 22 Nov `/people/` served 21 characters against 83,215 for `/people`. Of 49,695 sitemap addresses on 22 Nov, only `/` ends in a slash, and `/` does not redirect.

## Amendment, 2 Dec 2026

Ministry, portfolio, and office pages live at `/ministries/<slug>`, built from the stored name (`api/utils/ministry_slug.py`) with no id, because ministry ids change on scraper rebuilds. A folded name's slug answers its chain head's page, and the app replaces the address with the head's.

Note, 2 December 2026. Methods merged into Coverage: `/about/coverage/methods` and `/coverage/methods` permanently redirect to `/about/coverage`. Browsers preserve `#` anchors across redirects, and sections kept their ids (`#terms`, `#attribution`, `#gaps`, `#annex`).

Note, 2 December 2026. The Coverage and Policies rewrite split "Citing and linking" on `/about/policies` into "Citing the record" (`#citing-and-linking`) and "Linking to a page" (`#linking`).

Note, 3 December 2026. Royce rewrote and renamed that section to "Linking to the site" (`#linking`), stating only the promise and what readers see. This ADR's 18 October 2026 amendment is now the one place describing the 8-word check and the `#s{ordinal}` limit.

Note, 11 December 2026. Parliament sometimes revises a report by adding the note "[Please refer to Vernacular Speech.]" at the start of a paragraph, so a link shared before the revision matches nothing. When `anchor` matches no paragraph, the server tries once more with that note left out of the start of each paragraph, and a link that matched before still lands where it did (Royce, 11 Dec 2026). The page still prints the note.

Note, 20 December 2026. The three gap lists on `/about/coverage` moved to `docs/checks-and-gaps.md` (Royce's pick in inbox round 177), so their anchors `#missing-text`, `#who-spoke` and `#incomplete-details` now open the top of Coverage. `#attribution` and `#gaps` stay.

Note, 27 December 2026. Royce cut "Linking to the site" (`#linking`) on `/about/policies` to one sentence, "Links to reports and sittings never change.", so this ADR is the only place that says how paragraph links behave. "Citing the record" was removed, and its anchor `#citing-and-linking` now opens the top of Policies. The gap in page numbers moved to `docs/checks-and-gaps.md`.

## Amendment, 3 Dec 2026

A person id removed by a merge now 301-redirects to the kept person instead of leaving an empty old-name page. When scraper stage 9 merges two stored persons, it keeps the lower id, deletes the other row, and writes the old id to `person_redirect` in the same transaction. It rewrites older rows when their target merges again (keeping redirects single-hop) and refuses any run that would split a stored person so splits cannot silently reuse ids.

The site checks `person_redirect` only when `/people/{id}` finds no person, redirecting to the kept person's current slug and keeping the query string. The JSON API (`/api/people/{id}`) and `/search?person={id}` do not follow it (Royce, 3 Dec 2026).

Two cases stay uncovered. First, a from-scratch rebuild renumbers every person, so recovery is a dump restore, which keeps ids. Second, an unguarded alias note for Fong Sip Chee keys on person id 18 in `app/src/constants/people/constants.ts`: if person 18 lost a merge, the note would vanish without error (Royce, 3 Dec 2026). No person id had been lost to a merge when this shipped.

## Amendment, 5 Dec 2026

An Act page at `/acts/{sso_code}` stays permanent after the Act is repealed (Royce, round 105). Previously, the scraper's Act write deleted Acts dropped from a new Singapore Statutes Online harvest, turning their URLs into 404s.

Now the write keeps the Act row and its Legislative History entries, linking it to the SSO Repealed Acts listing (`act.repealed_act_entry_id`) when that listing holds the code under the Act's title, and refusing to run while any stored Act appears in neither source. The Act page displays the printed status word (Repealed, Spent, Expired, or Omitted) by the title and links Source to SSO's repealed copy. The 19 Act codes deleted on 13 November 2026 stay 404 because their rows are gone, including three renames whose history now sits under the new code: BMSMA2004 under BSMA2004, SDA1999 under SDCPA1999, and TCASA1993 under TVCA1993.

## Amendment, 11 Dec 2026

Each person has an Atom feed of their reports at `/people/{person_id}/feed.xml`. The address uses only the number, with no name slug, so a name change never moves it. Royce ruled the address permanent on 11 December 2026. It never moves.

A person id removed by a merge answers 301 to the kept person's feed. The site reads `person_redirect` only when no person has the id. The JSON API still does not follow merges. Each item's id is its report's address, so a reader app that follows the 301 shows no old item as new. An id with no person and no redirect answers 404. If feeds are withdrawn, the address answers 410 Gone.

A from-scratch rebuild renumbers people, so a subscriber would get another person's reports without warning. Recovery is the dump restore named in the 3 December amendment, which keeps ids.

## Amendment, 13 Dec 2026

The Sittings page has an Atom feed of the newest 20 sittings at `/sittings/feed.xml`. Royce approved the address on 13 December 2026, and it never moves. If feeds are withdrawn, it answers 410 Gone. Each item's id is its sitting's address, `/sittings/{YYYY-MM-DD}`, which this record already keeps permanent, so a reader app shows no old sitting as new.

## Amendment, 14 Dec 2026

Each ministry page with questions put to it has an Atom feed of the newest 100 of them at `/ministries/<slug>/feed.xml`. Royce approved the address on 14 December 2026 as a permanent address under this ADR, and it never moves. If feeds are withdrawn, it answers 410 Gone. Each item's id is its report's address, which this record already keeps permanent, so a reader app shows no old report as new.

The slug is name-based, like the ministry page's own. A folded former name's slug answers 301 to its chain head's feed, as it answers the head's page. The address answers for all 23 ministry pages with questions, 16 held today and 7 former, while only the 16 held today show the feed icon, because a former ministry's list no longer grows. The address still answers for a former ministry, so a ministry dissolved later keeps its feed address.

One gap stays open. After a future rename, the old slug's feed gets no new items until the scraper's hand-written lineage row for that rename lands.

## Amendment, 24 Dec 2026

One Budget year has a page at `/budgets/{year}`, and one head of it has `/budgets/{year}/head-{letter or number}`. Royce ruled both addresses. The year is the one the financial year starts in, as the record names it, so `/budgets/1967` holds the debates of December 1966. A head address is lower case, with a number keeping the zeros the record prints, as in `/budgets/1967/head-0601`. `head-V` redirects to `head-v`, and no other spelling of a number redirects. Before a refill of the budget rows is committed, whoever runs it compares the years and head numbers before and after, and each one that would disappear gets a redirect first. The dry run does not list them yet.

A head number points to one body within a year. On 24 December 2026, 18 pairs of year and head number had more than one printed spelling of the body, and each was one body, such as "VERTERINARY" and "VETERINARY" for Head 43 of 1956.

## Amendment, 25 Dec 2026

The scraper is about to store the Committee of Supply subject headings from 2013 on as paragraphs, about 7,070 of them. Each one moves the paragraphs after it down a number, and a link shared earlier still carries the old number.

For a Budget report of a sitting from 2013 on, the check now works like this. If paragraph `ordinal` starts with `anchor`, the server serves it, as before. If it does not, the server counts on from the top without the headings to find where paragraph `ordinal` used to be. It then picks the paragraph starting with `anchor` that is closest to either that place or `ordinal` itself, and the lower ordinal wins a tie. Every other report picks the one nearest to `ordinal`, as before. Until the headings are stored, every stored paragraph opens where it did (135,831 checked on the 3 December 2026 copy).

In a simulated write on the same copy, 446 of 90,107 old links would have opened another paragraph under the earlier rule, and 10 do under this one, in 9 reports. In each, the new paragraph at the old number starts with the same words, so nothing in the link tells the two apart. Royce accepted these 10 on 25 December 2026.

A link made after the headings are stored counts them, so the server measures from `ordinal` too. Measuring from the counted place as well has a small cost when such a paragraph later moves. With every paragraph of the changed reports moved down one place, 49 of 97,177 links opened another paragraph, against 38 under the earlier rule. With each moved up one place, the figures were 64 and 42.

## Second amendment, 25 Dec 2026

`/budgets` shows the newest Budget, as `/seats` shows the latest Parliament. It names that year's page as its canonical address and does not redirect, because a permanent redirect to `/budgets/2026` would be wrong once the 2027 Budget is in the record. The copy link on it gives the address with the year.

## Third amendment, 25 Dec 2026

Royce removed the Palette page. `/about/palette` and `/palette` permanently redirect to `/about`, so an old link still opens a page.
