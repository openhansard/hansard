# Checks, gaps, and corrections

The [Coverage page](https://openhansard.sg/about/coverage) gives a short summary of the error rates and the gaps. This page gives the checks and the gaps in full.

## How accurate it is

AI models compared random paragraphs with Parliament's text. In reports from 1955 to 2011, 0.07% of paragraphs had words under the wrong name, lost or repeated text, or events in the chamber shown as speech. Another 0.96% were cut in two or had words split or joined. For 2011 to 2025, the figures were 0.02% and 0.03%. The checks found none of these in the current Parliament. They cover only part of the archive, so they can miss mistakes, including in the current Parliament.

The [check reports](https://github.com/openhansard/hansard-scraper/tree/master/docs/report) give the findings. The [corrections log](https://github.com/openhansard/hansard/blob/master/docs/corrections.md) lists every mistake I've fixed. The [data-loss register](https://github.com/openhansard/hansard-scraper/blob/master/docs/data-loss-register.md) lists what the archive changes or leaves out when copying Parliament's text.

## What's missing or could be wrong

Most gaps and errors affect reports before 10 September 2012, when Parliament's website moved to a newer system.

The archive does not include debates of the Legislative Council (1948 to 1955). It also leaves out debates of Malaysia's House of Representatives (1963 to 1965), where fifteen Legislative Assembly members sat during those years. Those debates are in Malaysia's Official Report.

### Missing or damaged text

Text has five known problems:

- Report pages leave out text outside speeches, such as headings and lines before the first speaker. This is about 1.2% of the text from before 10 September 2012.
- From October 2011 to November 2016, the record prints page numbers, which the site doesn't show. Reports after 10 March 2011 have no column numbers.
- In 149 reports from before 10 September 2012, words run together, so a search for either word can miss the passage.
- Parliament's copy of some older reports has missing or damaged text.
- Parliament's copy of some older reports misreads letters in office titles. These appear in about 70 of 1,519 bars on Member pages, from 1957 to 2006, and also on ministry pages. The attendance list of 27 March 1985, for example, reads "Prime Ministdr" for Lee Kuan Yew; the sittings before and after read "Prime Minister".

### Speakers and people

Paragraph credits and members' parties have five limits:

- For a role such as "Mr Speaker" or "The Chairman", the archive links the paragraph to whoever held that role at the time. The name shown can be wrong if someone else took over the role and the record doesn't say so.
- Where the record prints neither a name nor a role, the archive sometimes works out who spoke from the rest of the report.
- About 9,000 paragraphs say "The Chairman" without a name, so the archive can't credit them to a person.
- 19 reports have not had the latest update to paragraph breaks and speaker links. Some stay as they are to keep corrections made by hand, and the rest still need fixes or decisions.
- A member's party change during a Parliament shows only with a note beside the party, under the [party-recording rule](https://openhansard.sg/about/policies#names).

### Reports and laws

Reports and laws have six limits:

- Attachments such as planned spending lists sometimes have the type "Presiding officer's statement", for statements by the presiding officer, the person running the sitting.
- Links from 526 Acts to their Bills use copies of Singapore Statutes Online taken on 13 November 2026. Changes made after that date aren't listed.
- The site lists 238 of the 300 laws no longer in force found in four copies of Singapore Statutes Online's Repealed Acts list: three Internet Archive captures (20 October 2020, 16 July 2024, and 31 December 2025) and a copy saved from a browser on 23 December 2026.
  - 61 laws are left out because no passed Bill in the archive matches them by title, and one more is left out because it has the same Singapore Statutes Online code as a current Act. Laws that stopped being in force after 23 December 2026 are missing because the copies stop there.
  - The listed Acts' pages mostly show Bills that made or changed them, and rarely show the Bill that repealed them (2 of the 238 show a Bill or law with "Repeal" in its title).
  - 212 of the 238 pages show when the law came into force, though at least seven laws started in stages and show only the first date. Dates came from current Acts' Legislative History on Singapore Statutes Online, archived revised editions in the Internet Archive's copies of that site, and each law's Acts Supplement page.
  - The other 26 pages show no date: 6 are Supply Acts, and I found no date I could rely on for the remaining 20.
  - Acts passed by Parliament but not yet in force appear in the site's Acts list only once they take effect.
- As of 30 November 2026, Parliament's online list lacks at least two Select Committee reports (reports from committees of MPs examining a Bill) that the debates show were presented. Bill timelines use that list, so a missing "Select Committee report" row doesn't mean the committee never reported.
- The site lists attached files only for sittings from 10 September 2012 onwards. Some older reports had attached files that the site doesn't list.
- The site lists recorded dissents and abstentions only from 23 October 2007 onwards, though MPs had them recorded earlier. The text of Parliament's sitting minutes before 2005 isn't online, and until May 2017 the minutes recorded dissents but not abstentions. Before 18 August 2015, the Official Report mostly printed single requests in an MP's own words rather than as a named list, so the archive doesn't pick them up.
