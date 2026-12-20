# Checks, gaps, and corrections

The [Coverage page](https://openhansard.sg/about/coverage) gives the error rates and a short summary of the gaps. This page gives the checks and the gaps in full.

## How accurate it is

Random checks found mistakes in 0.07% of paragraphs in reports from 1955 to 2011, and 0.02% in reports from 2011 to 2025. The checks found none in the paragraphs checked from the current Parliament. They cover only part of the archive, so they can miss mistakes, including in the current Parliament.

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

Paragraph credits and members' parties have three limits:

- About 9,000 paragraphs say "The Chairman" without a name, so the archive can't credit them to a person.
- 19 reports still use earlier paragraph breaks and speaker credits to keep corrections made by hand or because they need fixes or decisions. Parliament's reports are unchanged.
- A member's party change during a Parliament shows only with a note beside the party, under the [party-recording rule](https://openhansard.sg/about/policies#names).

### Reports and laws

Reports and laws have five limits:

- Attachments such as planned spending lists sometimes have the type "Presiding officer's statement", for statements by the presiding officer, the person running the sitting.
- Links from 526 Acts to their Bills use copies of Singapore Statutes Online taken on 13 November 2026. Changes made after that date aren't listed.
- The Acts list covers Singapore Statutes Online's current Acts and repealed Acts (laws that are no longer in force). Acts passed by Parliament but not yet in force sit in its separate Uncommenced list. The site lists them only once they take effect.
- As of 30 November 2026, Parliament's online list lacks at least two Select Committee reports (reports from committees of MPs examining a Bill) that the debates show were presented. Bill timelines use that list, so a missing "Select Committee report" row doesn't mean the committee never reported.
- The site lists attached files only for sittings from 10 September 2012 onwards. Some older reports had attached files that the site doesn't list.
