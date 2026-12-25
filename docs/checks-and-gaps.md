# Checks, gaps, and corrections

The [Coverage page](https://openhansard.sg/about/coverage) gives the error rates and a short summary of the gaps. This page gives the checks and the gaps in full.

## How accurate it is

AI models compared random paragraphs with Parliament's text. In reports from 1955 to 2011, 0.07% of paragraphs had words under the wrong name, lost or repeated text, or events in the chamber shown as speech. Another 0.96% were cut in two or had words split or joined. For 2011 to 2025, the figures were 0.02% and 0.03%. The checks found none of these in the current Parliament. They cover only part of the archive, so they can miss mistakes, including in the current Parliament.

Checks against Parliament's text looked for three kinds of mistake: words credited to the wrong person, text lost or repeated, and events in the debating chamber shown as someone's words.

The [check reports](https://github.com/openhansard/hansard-scraper/tree/master/docs/report) give the findings. The [corrections log](https://github.com/openhansard/hansard/blob/master/docs/corrections.md) lists every mistake I've fixed. The [data-loss register](https://github.com/openhansard/hansard-scraper/blob/master/docs/data-loss-register.md) lists what the archive changes or leaves out when copying Parliament's text.

## What's missing or could be wrong

Most gaps and errors affect reports before 10 September 2012, when Parliament's website moved to a newer system.

### Missing or damaged text

Text has four known problems:

- Report pages leave out text outside speeches, such as headings and lines before the first speaker. This is about 1.2% of the text from before 10 September 2012.
- In 149 reports from before that date, words run together, so a search for either word can miss the passage.
- Parliament's copy of some older reports has missing or damaged text.
- Parliament's copy of some older reports misreads letters in office titles. These appear in about 70 of 1,519 bars on Member pages, from 1957 to 2006, and also on ministry pages. The attendance list of 27 March 1985, for example, reads "Prime Ministdr" for Lee Kuan Yew; the sittings before and after read "Prime Minister".

### Speakers and people

Paragraph credits and members' parties have four limits:

- For a role such as "Mr Speaker" or "The Chairman", the archive credits whoever held the role at that time. If the role changed hands without a note in the record, that credit can be wrong.
- About 9,000 paragraphs say "The Chairman" without a name, so the archive can't credit them to a person.
- 19 reports still use earlier paragraph breaks and speaker credits to keep corrections made by hand or because they need fixes or decisions. Parliament's reports are unchanged.
- A member's party change during a Parliament shows only with a note beside the party, under the [party-recording rule](https://openhansard.sg/about/policies#names).

### Reports and laws

Reports and laws have five limits:

- Attachments such as planned spending lists sometimes have the type "Presiding officer's statement", for statements by the presiding officer, the person running the sitting.
- Links from 526 Acts to their Bills use copies of Singapore Statutes Online taken on 13 November 2026. Changes made after that date aren't listed.
- The site lists 224 of the 286 laws no longer in force found in two archived copies of Singapore Statutes Online's Repealed Acts list (20 October 2020 and 16 July 2024). 61 are left out because no passed Bill in the archive matches them by title, and laws taken off the statute book after 16 July 2024 are missing because the copies stop there. The listed Acts' pages mostly show Bills that made or changed them and rarely show the Bill that repealed them. Of the 224 pages, 118 show when the law came into force, though seven laws started in stages and show only the first date. Dates came from current Acts' Legislative History on Singapore Statutes Online and archived revised editions in the Internet Archive's copies of that site. The other 106 pages show no date. Of these, 77 are Supply Acts, and we found no date we could rely on for the remaining 29. Acts passed by Parliament but not yet in force appear in the site's Acts list only once they take effect.
- As of 30 November 2026, Parliament's online list lacks at least two Select Committee reports (reports from committees of MPs examining a Bill) that the debates show were presented. Bill timelines use that list, so a missing "Select Committee report" row doesn't mean the committee never reported.
- The site lists attached files only for sittings from 10 September 2012 onwards. Some older reports had attached files that the site doesn't list.
