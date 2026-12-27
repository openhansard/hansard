import { SiteChangeTier } from '@/constants/changes/enums'
import { PersonPutForwardFilter } from '@/constants/people/enums'
import { ReportType, ReportTypeGroup } from '@/constants/reports/enums'
import { SearchTab } from '@/constants/search/enums'
import type { SiteChange } from '@/types/changes/interfaces'
import { linkOptions } from '@tanstack/react-router'

export const SITE_CHANGES: SiteChange[] = [
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Search finds other spellings of many words',
    body: 'On Search and Recorded votes, labour now finds labor too, and wellbeing finds well-being. If you type the rarer spelling, a line below the count names the spelling added. The link on that line puts your word in quotes for an exact match. If no paragraph matches, Search can tell you which of your unquoted words appear in no report. It sometimes suggests a similar word.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'labor shortage', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MAJOR,
    heading: 'Browse each Budget spending debate',
    body: 'Each Budget spending debate from 1956 to 2026 now has a page. Select a name under Committee of Supply on a Budget page. Each page links to the debate and, where recorded, shows office holders who spoke and sums voted. From 2004, pages with subject headings list MPs and their subjects, each opening that part of the report. Most other pages list members who spoke.',
    examples: [
      {
        label: 'Ministry of Trade and Industry, Budget 2026',
        options: linkOptions({
          to: '/budgets/$year/head-{$code}',
          params: { year: '2026', code: 'v' },
        }),
      },
    ],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MINOR,
    heading: 'Subject headings in Budget spending debates',
    body: 'Budget debates on each ministry\'s spending (Committee of Supply debates) now show printed subject headings between the paragraphs for 2012 to 2026. Debates from 2004 to 2011 already did. Search finds the headings too: "Better Public Transport Connection" in quotes matches that heading in the 12 April 2016 debate.',
    examples: [
      {
        label: '12 April 2016 debate',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'budget-730' },
        }),
      },
    ],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MINOR,
    heading: "Follow a year's Budget in order",
    body: "Each year from 1956 to 2026 now has a Budget page. In order, it lists the Statement and debate, spending debates by ministry or other body, totals voted where printed, and Supply or Appropriation Bill readings. Each date opens that day's report. Look for a Budget link at the top of Budget Statements and debates, Supply Bill readings or Supply Act pages.",
    examples: [
      {
        label: 'See Budget 2026',
        options: linkOptions({
          to: '/budgets/$year',
          params: { year: '2026' },
        }),
      },
    ],
  },
  {
    date: '2026-12-24',
    tier: SiteChangeTier.MINOR,
    heading: 'Search across related report types',
    body: 'The "Type" menu on Search now has four groups. Choose a group, such as "All statements", to include every report type listed under it.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { type: ReportTypeGroup.STATEMENT },
        }),
      },
    ],
  },
  {
    date: '2026-12-21',
    tier: SiteChangeTier.MINOR,
    heading: 'See what a Member put forward',
    body: 'The new "Put forward" tab on a Member\'s page lists Bills, motions, adjournment matters, and petitions by Parliament. Separate headings show where another member moved the item or the Member acted for a Minister.',
    examples: [
      {
        label: 'Member page',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
          search: { filter: PersonPutForwardFilter.PUT_FORWARD },
        }),
      },
    ],
  },
  {
    date: '2026-12-17',
    tier: SiteChangeTier.MAJOR,
    heading: 'Follow every turn in a report',
    body: '"Who spoke" now lists every turn in order, including when a Member speaks again. On wide screens, the list sits beside the text and marks the turn you\'re reading. On smaller screens, open it from the bar that appears as you scroll into the report. Pick a turn to jump there; your browser\'s Back button returns you to your previous place.',
    examples: [
      {
        label: 'Digital Infrastructure Bill',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-817' },
        }),
      },
    ],
  },
  {
    date: '2026-12-16',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse organisations by ministry',
    body: "The new Organisations page lists organisations tied to the Government that Parliament has named, past and present. Each sits under the ministry that answers for it. Select a name to search Parliament's records for the names the organisation has used. Select a ministry heading to open its page. Filter the list by name or short form.",
    examples: [
      {
        label: 'Organisations',
        options: linkOptions({ to: '/organisations' }),
      },
    ],
  },
  {
    date: '2026-12-16',
    tier: SiteChangeTier.PATCH,
    heading: 'Search for initials in quotes',
    body: 'A word of two to five capital letters alone in quotes now matches capitals only.',
    examples: [],
  },
  {
    date: '2026-12-14',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse and follow questions to ministries',
    body: 'Ministry pages now list questions put to them, including written answers and questions to their former names. Titles appear under sitting dates and report types, newest sitting first. A Member\'s "All reports" and "Questions asked" tabs use the same layout. Earlier sittings load as you scroll. Current ministries also have a feed icon beside Copy link for their newest 100 questions.',
    examples: [
      {
        label: 'Health',
        options: linkOptions({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: 'health' },
        }),
      },
      {
        label: 'Member page',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
    ],
  },
  {
    date: '2026-12-13',
    tier: SiteChangeTier.MINOR,
    heading: 'A feed of sittings, and a feed icon on Member pages',
    body: "The Sittings page now has a feed of the newest 20 sittings. A feed icon beside Copy link on the Sittings page and on every Member's page copies the feed's address. Paste it into a feed reader app.",
    examples: [
      { label: 'Sittings page', options: linkOptions({ to: '/sittings' }) },
      {
        label: 'Member page',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
    ],
  },
  {
    date: '2026-12-12',
    tier: SiteChangeTier.MAJOR,
    heading: 'Connect Open Hansard to an AI assistant',
    body: "A new AI assistants page gives the connection address and setup steps for Claude, ChatGPT, and Harvey, along with three example prompts. Once connected, an assistant can search debates, read reports, trace an Act through its Bills, and check a member's record. The connection is free, needs no account or password, and only reads public records.",
    examples: [
      {
        label: 'Open AI assistants',
        options: linkOptions({ to: '/about/ai-assistants' }),
      },
    ],
  },
  {
    date: '2026-12-11',
    tier: SiteChangeTier.MINOR,
    heading: "Follow a Member's reports in a feed reader",
    body: "Paste a Member's page address into a feed reader app to follow their reports without checking the site. The feed lists their newest 100 reports, including written answers. Each item opens at the Member's first paragraph.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
    ],
  },
  {
    date: '2026-12-11',
    tier: SiteChangeTier.PATCH,
    heading: 'Notes on reports Parliament revised',
    body: "Where Parliament changed a report's text after the archive first stored it, the report page now shows Parliament's revised text.",
    examples: [],
  },
  {
    date: '2026-12-10',
    tier: SiteChangeTier.MAJOR,
    heading: 'Search whole reports',
    body: 'The "Report matches" tab on Search replaces "Title matches" and searches each report\'s title and full text. It finds a report when the title and paragraphs together hold more than half of your search words, along with every word you join with `AND`. When a speech search finds no matching paragraph, a "Search whole reports" link appears.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'housing', person: 255, tab: SearchTab.REPORTS },
        }),
      },
    ],
  },
  {
    date: '2026-12-10',
    tier: SiteChangeTier.PATCH,
    heading: 'Repeated questions count once on Member pages',
    body: 'When a question is printed in more than one report, "Questions asked" on a Member\'s page now counts it once, in one of those reports.',
    examples: [],
  },
  {
    date: '2026-12-08',
    tier: SiteChangeTier.MINOR,
    heading: 'Seats pages for each Legislative Assembly and Parliament',
    body: 'Follow the Parliament or Legislative Assembly link on a sitting or report page to open its Seats page. The page shows the Members of that Legislative Assembly or Parliament as they stood at its opening sitting, with a row for each party, a square for each Member, and the names under the squares. Use the row of numbers to pick another Legislative Assembly or Parliament.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/seats/{-$legislatureKey}',
          params: { legislatureKey: 'parliament-15' },
        }),
      },
    ],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse the three Legislative Assembly terms',
    body: "You can now browse the Legislative Assembly by its three elected terms: 1955 to 1959, 1959 to 1963, and 1963 to 1965. Lee Kuan Yew's page shows a separate column for each of the three terms.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '29-lee-kuan-yew' },
        }),
      },
    ],
  },
  {
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Filter Search by ministry',
    body: 'Use the Ministry filter on Search to narrow speech and report results to parliamentary questions put to one ministry. The list offers only ministries with questions put to them.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { person: 255, ministry: 'energy-trade-and-industry' },
        }),
      },
    ],
  },
  {
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Links to cited and related reports',
    body: 'When a report cites another report by title, the quoted title now links to the cited report. Report pages also show lines under the text, such as "Related" and "Corrected by", for continuations and corrections.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25764' },
        }),
      },
    ],
  },
  {
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Attached files on report and sitting pages',
    body: 'Report and sitting pages now include an "Attached files" list for sittings from 10 September 2012, showing each file\'s printed title. Superscript numbers in the report text and after report titles on a sitting page link to each file. A file whose address no longer works carries a "[dead link]" mark that opens the date it was checked.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'ministerial-statement-2952' },
        }),
      },
    ],
  },
  {
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Permission to be absent on sitting pages',
    body: "On a sitting page's Attendance, an Absent Member whose record prints permission to be absent for that sitting now has a gold square. Hover or tap the square to see the Member's name and the sentence noting that permission.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-11-04' },
        }),
      },
    ],
  },
  {
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'The question decided in report divisions',
    body: 'A division in a report now shows the question it decided, as the record printed it. Where the archive holds the motion the question referred to, that motion appears on a line below it. Divisions in Bill reports leave the question out because the report title already names the reading.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'motion-2464' },
        }),
      },
    ],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.MINOR,
    heading: 'Attendance and report lists on sitting pages',
    body: "Sitting pages now show Attendance above the reports as Present and Absent rows of squares, with a name on hover and each row's Members and seats on tap. Tap or hover a name in Attendance or a vote list to open a card showing that Member's party, seat, and office as printed that day. Below Attendance, reports appear as title lines under a heading for each type, in the order the record prints them.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-10-07' },
        }),
      },
    ],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse every sitting by year',
    body: 'The Sittings page now lists every sitting by year, newest first, back to 1955. Each day shows its date, separate counts for House and written reports, and its first three House report titles with how many more the sitting holds. Use the year list on larger screens or the year picker on a phone to jump to any year.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/sittings', search: { year: 2026 } }),
      },
    ],
  },
  {
    date: '2026-12-04',
    tier: SiteChangeTier.MINOR,
    heading: 'Who spoke in a report',
    body: 'Use "Who spoke" in the report header to list Members in the order they first spoke and follow a linked name to their first paragraph. The button appears on reports with three or more Members speaking, excluding the presiding officer, but not on written answers.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'oral-answer-4089' },
        }),
      },
    ],
  },
  {
    date: '2026-12-03',
    tier: SiteChangeTier.MINOR,
    heading: 'Division tags on report lists',
    body: 'Report lists on sitting pages, Member pages, and Search mark reports that went to a division with a gold tag. Tap the tag to read its definition. All dotted-underlined terms now open on tap, so you can read their definitions on a phone too.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2025-02-04' },
        }),
      },
    ],
  },
  {
    date: '2026-12-03',
    tier: SiteChangeTier.MINOR,
    heading: 'Find sitting MPs on People',
    body: 'Choose "Sitting MPs" under Parliament on the People page to list Members of the current Parliament. Names appear under letter headings, including when you search by name. Choose "Any constituency" to clear a constituency without losing your other filters.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people',
          search: { sitting: 'true', constituency: 'Punggol' },
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    tier: SiteChangeTier.MAJOR,
    heading: 'Votes by party in reports',
    body: "Where the archive has a division's list of names, a chart below the count in the report shows how each party voted. Open a row to see the Members' names, with Ayes and Noes listed separately when a party voted both ways.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: '00075636-WA.00073111-ZZ_1' },
          hash: 's247',
          hashScrollIntoView: false,
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse ministries and their office holders',
    body: 'Open Ministries from the People page to browse the index and see who holds each office today. Each ministry has a page showing its office holders across Parliaments. Where a ministry has changed name, the chart shows its earlier names as printed in the record.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: 'energy-trade-and-industry' },
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    tier: SiteChangeTier.MINOR,
    heading: "Open reports at a Member's first paragraph",
    body: 'Opening a report from "All reports" or "Questions asked" on a Member\'s page takes you to their first paragraph in it. You can start reading their contribution without searching through the report.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
          hash: 'reports',
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    tier: SiteChangeTier.MINOR,
    heading: "Filter a Member's reports by type",
    body: 'On a Member\'s page, you can filter "All reports" by report type, such as Motion, Bill, or Written answer, to find the reports they spoke in.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
          search: { type: ReportType.WRITTEN_ANSWER },
          hash: 'reports',
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    tier: SiteChangeTier.PATCH,
    heading: 'Print reports and sitting pages',
    body: 'Report and sitting pages now print without the menus and buttons.',
    examples: [],
  },
  {
    date: '2026-12-01',
    tier: SiteChangeTier.MINOR,
    heading: 'Parliamentary career timelines',
    body: "Follow a Member's party affiliations, constituencies, and offices across Parliaments in one chart. For each Parliament, it also shows paragraphs spoken, questions asked, Bills spoken on, and sittings present and absent.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
    ],
  },
  {
    date: '2026-11-30',
    tier: SiteChangeTier.MINOR,
    heading: 'Search with wildcards and find nearby words',
    body: 'Search for alternative spellings with wildcards: `organi?ation` finds organisation and organization. Use `#budget` to match that exact word form. To find words near each other, `law /3 order` matches both words up to three words apart in either order.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'organi?ation', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-11-21',
    tier: SiteChangeTier.MINOR,
    heading: 'Images and transcribed tables',
    body: 'Report pages include tables, division lists, notes, and charts that the Official Report printed as images. Where the archive has a typed copy, the page shows that copy with a "source" link to the image; otherwise, it shows the image itself.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-23348' },
        }),
      },
    ],
  },
  {
    date: '2026-11-14',
    tier: SiteChangeTier.MAJOR,
    heading: 'Trace Acts, Bills, and their debates',
    body: 'Browse an Act\'s history, including amendments and when it took effect, and open the debates at each Bill reading. On a Bill debate page, the Timeline button links its first, second, and third readings and names the Act it became or amended. You can also narrow a search to debates on one Act. A Member\'s page has a "Bills spoken on" tab listing the Bills they spoke on.',
    examples: [
      {
        label: 'See an Act',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'CLLTCA2019' },
        }),
      },
      {
        label: 'See a Bill',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-375' },
        }),
      },
    ],
  },
  {
    date: '2026-11-13',
    tier: SiteChangeTier.MINOR,
    heading: 'Exclude terms and use legal abbreviations',
    body: 'Exclude words or phrases from a search with `NOT`, as in `housing NOT HDB`. Search also reads legal abbreviations in full, so `s 33B` finds section 33B.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'housing NOT HDB', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-11-07',
    tier: SiteChangeTier.MINOR,
    heading: "Read a sitting's reports in order",
    body: "Each report page links to the previous and next report in the same sitting, so you can follow the sitting's business in order.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'oral-answer-4089' },
        }),
      },
    ],
  },
  {
    date: '2026-11-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Parliamentary questions by Member',
    body: 'A Member\'s page shows how many parliamentary questions they asked in each Parliament. Choose "Questions asked" to browse the reports containing their questions to ministers, whether asked aloud at Question Time or in writing.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
    ],
  },
  {
    date: '2026-10-29',
    tier: SiteChangeTier.MINOR,
    heading: 'Newest search results first',
    body: 'When you search for words, results appear newest first by default. You can still use Sort to choose relevance or oldest first.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'housing', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-10-24',
    tier: SiteChangeTier.MINOR,
    heading: 'Column numbers in reports and citations',
    body: 'Older reports show printed column numbers where the archive has them, and Copy citation includes the column number for a paragraph. On a report page, turn on Column numbers under Appearance to see the numbers beside the text.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: '00004819-WA.00004598-WA_1' },
        }),
      },
    ],
  },
  {
    date: '2026-10-24',
    tier: SiteChangeTier.MINOR,
    heading: 'Search with only excluded words',
    body: 'With a person or constituency filter, you can search for `-housing` to find paragraphs without that word. You no longer need to include a word to search for as well.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: '-housing', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-10-23',
    tier: SiteChangeTier.MAJOR,
    heading: 'Open search results at the matching paragraph',
    body: 'Opening a search result takes you to the matching paragraph in the report, so you can read it in context without finding it again.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'transport', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-10-23',
    tier: SiteChangeTier.MAJOR,
    heading: 'Find Members and speeches by constituency',
    body: 'Find Members by constituency on the People page, or search for speeches by whoever represented a constituency on the date of the speech. Both pages have a constituency picker. On Search, choosing a Parliament narrows the people and constituencies you can select.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'housing', constituency: 'punggol' },
        }),
      },
    ],
  },
  {
    date: '2026-10-23',
    tier: SiteChangeTier.MINOR,
    heading: 'Text size and text width settings',
    body: 'On a report page, use Appearance in the header to choose Small, Standard, or Large text, and Standard or Wide text width on larger screens. The menu also has Automatic, Light, and Dark colour settings on every page.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'oral-answer-4089' },
        }),
      },
    ],
  },
  {
    date: '2026-10-22',
    tier: SiteChangeTier.MINOR,
    heading: 'Search for exact word forms',
    body: 'Put a word in quotes to find only that form: `"housing"` leaves out house. This works in speech text and report titles; words without quotes still match other forms.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: '"housing"', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-10-20',
    tier: SiteChangeTier.MAJOR,
    heading: 'Open Hansard opens to the public',
    body: "I opened Open Hansard to the public. You can search debates of the Legislative Assembly and Parliament of Singapore since 22 April 1955, browse sittings and reports, and read a Member's speeches.",
    examples: [],
  },
]
