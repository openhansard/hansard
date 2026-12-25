# 0012. Search may name an Act the words contain

As this decision stands today, search shows an Act note when the typed words contain a stored Act title (with or without its year) or a matching Bill name, using ADR 0011's fixed clean-up. Alone, the note links to the Act's page; with extra words, it links to a search for those words within that Act's debates. It takes priority over the year and name notes, leaves results untouched, and departs from ADR 0010 gates G4 and G7 (one cacheable API request for Act titles, spanning API and frontend).

On 12 November 2026 a law graduate said Open Hansard was not good enough for legal research, because typing a statute's name did not lead to the debates on it. Lawyers read those debates to apply the purposive interpretation test. `"Employment Act"` returned over 1,000 passing mentions, led by written answers from 2000, 2005, and 2024, with nothing connecting the Act to the Bills that amended it. The law-links data and Act pages already hold that chain, but a reader starting in search never reached them.

ADR 0010 did not allow a note for this. Under gate G4 a note may read only tables the page already loads, so it cannot check typed words against the 523 Act titles without an extra request, and gate G7 holds a note to one subsystem with no extra request. On 12 November 2026 Royce ruled to add a third note alongside the year and name notes. The Act note matches a stored Act title after ADR 0011's fixed clean-up, with or without the title's year ("Employment Act" matches "Employment Act 1968"), links to the Act page, and leaves results alone. It passes every ADR 0010 gate except G4 and G7: the page loads Act titles in one cacheable API request, spanning API and frontend. ADR 0010's ban on acronym expansion still holds, so "POHA" shows no note. The cost is one extra request on the search page and a note that misses any Act typed under a short name its title does not contain.

## Amendment, 12 Nov 2026

Later on 12 November 2026 Royce ruled that the Act pages stay hidden while the law graduate tests them: "we do not display the link anywhere on our webpage. This will be a hidden page." Until he gives his go-ahead and they release, no page links to an Act page, so the search note waits.

## Amendment, 14 Nov 2026

Royce released the Act pages on 14 November 2026, before the law graduate's go-ahead. The header and phone menus link the Acts list, the `noindex` tag is gone from `/acts` and paths under it, and the sitemap lists the Act pages. The Act note on search still waited on Royce.

## Second amendment, 14 Nov 2026

Later on 14 November 2026 Royce approved building the note and chose its link behaviour from three drafts in the hansard inbox:

- When the query is the Act's name alone, the note links to the Act page ("See the Bills and debates on Employment Act 1968").
- When the query has extra words besides the name, the note links to a search for those words within debates on the Act via the Act filter (`"Misuse of Drugs Act" 33B` links to "Search debates on Misuse of Drugs Act 1973 for "33B"").

Two implementation calls were made. Quote marks around the name do not stop the note, because lawyers often quote statute names, whereas operator syntax (a leading hyphen, `%`, `OR`, or `NOT`) does, as for the year note. Because ADR 0010 allows one note per page, a query that names an Act and also ends in a year or names a person shows the Act note instead, keeping those words in its link.

Gate G8 ran on live data with eight firing queries: five led straight to the debates asked about, two mostly did, and "Personal Data Protection Act consent" was weak because newest-first ordering puts a 2026 Bill above the 2012 and 2020 debates. Four queries stayed silent as expected: "POHA", "Misuse of Drugs", "Employment Act NOT foreign", and "employment law retrenchment".

## Amendment, 10 Dec 2026

On 10 December 2026 Royce ruled that the Act note also triggers on a Bill's name. A Bill name matches an Act title with "Bill" in place of "Act", ignoring "(Amendment)" or "(Amendment No. 2)" before "Bill", so "Misuse of Drugs (Amendment) Bill" names the Misuse of Drugs Act 1973. When two Acts share the matched name and no typed year picks one, no note shows: "Supply Bill" shows none, while "Supply Bill 2026" names the Supply Act 2026. The Bill note uses its own sentence wording, and its links work as before.

Gate G8 ran on live data with eight firing Bill names: three Act pages list the typed Bill itself, four hold debates on Bills amending the Act, and the search link for "Misuse of Drugs (Amendment) Bill courier substantive assistance" leads to the 12 November 2012 second reading. Because the Penal Code and Companies Act pages hold 86 and 127 entries, a reader scrolls to find a specific Bill. Four queries stayed silent as expected: "Supply Bill", "Supply Act 2019", "Constitution (Amendment) Bill", and "Workplace Fairness Bill".

## Amendment, 25 Dec 2026: a Budget note

On 25 December 2026 Royce ruled that search also points to a Budget page. The note shows when the typed words are "budget" and one year, in either order and any case, and nothing else: no other word, quote, operator or filter, and only for a year that has a Budget page. It is one link, "See Budget 2024", to that page, and it takes the year note's place.

The ground is a measured miss. On that day "budget 2024", "2024 budget" and "budget 2026" had none of that Budget's own reports in the first ten rows of either tab. Paragraph search needs both words in one paragraph, and a report's Budget year is a stored field, not text. The year note did not help, because a Budget's year is its financial year: the 1967 Budget was debated from December 1966, so the year note's link led to debates on Budget 1968. The note is not a way to reach the Budget pages from Home, and it does not open the door to a note for each page of the site.

It passes every ADR 0010 gate except G4, because the search page does not otherwise load the Budget years. It asks for them, one short list that is kept for later searches, only when the words fit. "2024 budget debate" and "budget statement 2024" stay without the note, because reading them would need the synonym list G4 bans. Clicks are counted with no search words sent, together with the other notes' clicks, and the note is deleted if a quarter shows none.

Gate G8 ran on live data. Eight firing queries each opened the Budget they named: "budget 2024", "2024 budget", "Budget 1967", "BUDGET 2026", "budget 1997", "budget 2006", "1956 budget" and "budget 2013". Nine others showed no Budget note, among them "budget", "budget airline", "budget 2024 MOE", "budget 2027" and "budget 1955".
