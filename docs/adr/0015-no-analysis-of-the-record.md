# 0015. The site publishes no analysis of the record

The site collects Singapore's Hansard and sorts it so a reader can browse it. It publishes no analysis of what it holds. On 17 November 2026 Royce ruled out three kinds of analysis even where the data would support them: comparing parties with each other, ranking members by a measure such as how often they speak, and tracing how a member's views shifted over the years. The maintainers hold political views, as everyone does, and an analysis they chose to run and publish would carry those views in what it measured and how it framed the result. A reader who saw one side favoured would have reason to doubt the record beside it. The palette keeps clear of party colours for the same reason (ADR 0005), except on the Seats page (see the amendment below). The test is what a count runs over. A count within one report, sitting, division or person sorts the record. A count that sets members or parties side by side across the record draws a conclusion, and a list of people or parties ordered by a count is a ranking whatever its heading says. The API and any file sent to a researcher follow the same test as a page. They carry record rows and counts within one item, never a total across members or parties, because researchers run their own analysis on the record (scraper `docs/vision.md`, Scope). A proposal near the line goes to Royce as Hold, never Do. Anyone adding a comparison of parties, a ranking of members or an account of how a member's views changed needs to overturn this ADR first.

## Each side of the line

In scope, because each counts within one item:

- The party breakdown of one division's vote.
- The counts on one person's page, by Parliament.
- A member's speeches, offices and Bills, listed by date.
- A party filter on search.
- The seats of one legislature at its opening, one square per member in the party's colour, with a count for each party in that room.

Out of scope, because each sets members or parties side by side across the record:

- Paragraphs per member in each Parliament, by party.
- The people list, or any list, sortable by a count.
- A "voted with their party" share on a person's page, or a line saying most votes follow party lines.
- A summary of how a member's stand on a subject changed.
- A party filter that shows hit counts beside each party.
- A file of counts by member sent to a researcher.

## Attendance is never grouped by party

On 5 December 2026 Royce ruled that attendance is never grouped by party, even within one sitting, which is an exception to the test above. The attendance list prints names with no party and no cause of absence. Since October 1981, 874 of the 1,184 sittings with an opposition member had every opposition member present while some PAP members were absent, and in the 15th Parliament office holders account for 173 of the PAP's 267 absences. Rows by party would draw that pattern on most sitting pages with no cause beside it, which is the comparison of parties this ADR rules out. A sitting page lists who was present and absent without party, and no page, preview or API response counts a party's attendance. Once the leave data is released, the record's printed permission to be absent may go beside a member's name.

## How much someone spoke picks no one

On 2 December 2026 Royce ruled that how much a member spoke is no reason to put them forward, even within one debate: "A person can speak but be full of hot air, another can be terse but impactful." Within one item, a count of what someone said may be shown, but it never picks or orders people. A report's link preview names the first three people to speak, in the record's order, and no longer the three with the most paragraphs.

## Amendment, 7 Dec 2026

On 7 Dec 2026 Royce ruled that the Seats page draws each member's square in the party's own colours (round 147 and round 148 in `plans/inbox-log.md`; ADR 0005 has the sources). That ends the palette's keeping clear of party colours on that one page and nowhere else. The test above is unchanged. The page counts within one item, the opening list of one legislature, as one division's party breakdown does. It compares no two legislatures, orders no party or member by a count, and shows no attendance. A reader who picks another legislature from the select sees another room. Anyone adding party colours to another page needs to overturn this ADR first.
