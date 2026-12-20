# 0013. An Act's Bill links show the date they run to

As this decision stands today, Act pages show their Bill links rather than hiding partially linked Acts, and since 13 November 2026 all 526 Acts come from same-day Singapore Statutes Online (SSO) copies. One date now covers every Act and is stated once in Known gaps on `/about/coverage`, so the per-Act copy date planned below is not needed. Whether an individual Act page also displays that date remains open for a ruling.

On 12 November 2026 Royce ruled to show an Act's Bill links alongside the date they run to, instead of hiding links on any Act that a later amendment had left unlinked. At that time, stored Legislative Histories stopped in October 2024 while 174 current Acts had changed since then, so hiding would have removed links from at least 133 of the 482 Acts fully linked up to October 2024. Every Act's links are complete only as far as the printed record they were read from, and new amending Acts keep opening the gap. Each Act page therefore carries the line "Bills linked up to {date}. Later changes are not linked yet." (with the date formatted like "14 October 2024").

The date had to be the as-at date of the SSO copy that Act's links were read from, not the latest reading date in its history, because copies taken in July 2024 and December 2024 can both end on the same amendment. Hand-kept links belong to the same printed history and take the same date. An Act with no printed history or no stored copy date would show no line; the page would not borrow another Act's date and would not use one date for all Acts.

Nothing is built yet, because the database does not hold copy dates. On the 9 November 2026 copy, `act` held only `id`, `sso_code`, and `title`, and `acthistoryentry` held the printed reading dates and no capture date. The scraper read each Act from an Internet Archive copy of its SSO PDF taken between July and December 2024, and the copy's timestamp was not kept in the database. The latest second or third reading date anywhere was 14 October 2024 (the end of the longest history, not any copy's as-at date), and 27 Acts had no history. Building the line waits on a scraper migration and a row in the scraper's data-loss register. Production holds no eGazette rows and the Act page does not read them, so the line says nothing about eGazette; any future eGazette links would require their own date ruling.

On 13 November 2026 Royce stripped the Act page down to each entry's title and report rows, removing the temporary note under the title ("This history comes from copies of SSO taken between July and December 2024. Later amendments are not listed yet."). Whether a dated line goes on the stripped page once the scraper stores a copy date needs a new ruling. The gap still holds, and it goes into Known gaps on `/about/coverage/methods` when the Act pages are released, because the methods page is public and the Act pages are still hidden.

## Amendment, 3 Dec 2026

The premise of differing per-Act dates no longer holds. On 13 November 2026 the scraper read all 526 Acts from SSO copies taken that day (`hansard-scraper` `docs/vision.md`), so every Act's Legislative History runs to the same date and includes Acts of 2026. One date now covers every Act, so Known gaps on `/about/coverage` states it once, and storing a per-Act copy date is no longer needed. Whether an individual Act page shows that date stays open for a ruling.

## Amendment, 20 Dec 2026

The one date moved with the rest of the known gaps to [checks-and-gaps.md](../checks-and-gaps.md), which `/about/coverage` links. Coverage now keeps only the error rates and one line on the gaps. Royce's pick of 20 December 2026 (inbox round 177, draft 1).
