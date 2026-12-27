import { ActStatus } from '@/constants/acts/enums'
import { SiteChangeTier } from '@/constants/changes/enums'
import {
  PersonPutForwardFilter,
  PersonReportFilter,
} from '@/constants/people/enums'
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
    date: '2026-12-24',
    tier: SiteChangeTier.MINOR,
    heading: 'When Search opens Report matches',
    body: 'If no paragraph contains all your words but whole reports match, Search opens "Report matches" and explains why. When your words appear in the body of a report, you can see who spoke and read a matching sentence.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'energy prices household rebates', person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-12-24',
    tier: SiteChangeTier.PATCH,
    heading: 'Searches that timed out',
    body: 'Searches that used to time out now return results for common phrases in quotes on "Paragraph matches" and "Report matches", and for wildcards or excluded phrases on "Report matches".',
    examples: [],
  },
  {
    date: '2026-12-23',
    tier: SiteChangeTier.MINOR,
    heading: 'Bill readings and recorded votes in search results',
    body: 'Search results now show which reading of a Bill each report covers. "Paragraph matches" also marks reports that include a recorded vote.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { q: 'investments', person: 255, type: ReportType.BILL },
        }),
      },
    ],
  },
  {
    date: '2026-12-23',
    tier: SiteChangeTier.PATCH,
    heading: 'Legal references in longer searches',
    body: 'In "Report matches", reports containing more of your search words rank higher, and a reference such as `s 9A` counts as one word.',
    examples: [],
  },
  {
    date: '2026-12-22',
    tier: SiteChangeTier.MINOR,
    heading: 'Debates over several sittings',
    body: 'When a debate runs over several sittings, open "Timeline" to go to another day\'s report. This works for debates on motions, ministerial statements, the President\'s Address, and the Budget Statement.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'president-address-2698' },
        }),
      },
    ],
  },
  {
    date: '2026-12-22',
    tier: SiteChangeTier.MINOR,
    heading: 'Acts no longer in force',
    body: 'Choose "No longer in force" on Acts to find older laws and search their debates. Each Act\'s page lists its Bills and, where known, the date the law took effect.',
    examples: [
      {
        label: 'Acts list',
        options: linkOptions({
          to: '/acts',
          search: { status: ActStatus.REPEALED },
        }),
      },
      {
        label: 'Accountants Act',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'AA1987' },
        }),
      },
    ],
  },
  {
    date: '2026-12-22',
    tier: SiteChangeTier.PATCH,
    heading: 'Subsidiary legislation before Parliament',
    body: '"How Parliament works" explains that only some Acts require subsidiary legislation (details of a law filled in later) to go before Parliament.',
    examples: [],
  },
  {
    date: '2026-12-22',
    tier: SiteChangeTier.PATCH,
    heading: "Open Hansard's first financial statement",
    body: '"Support the site" now says Open Hansard will publish its first financial statement in January 2028.',
    examples: [],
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
    date: '2026-12-19',
    tier: SiteChangeTier.PATCH,
    heading: "Loading a Member's reports",
    body: "The list of reports on a Member's page now loads faster, especially for Members with many reports.",
    examples: [],
  },
  {
    date: '2026-12-18',
    tier: SiteChangeTier.MINOR,
    heading: "Search a Member's questions",
    body: 'On a Member\'s page, open "Questions asked" ("Questions" on a phone) and choose "Search these questions". You can then search the Member\'s own words in those reports.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
          search: { filter: PersonReportFilter.ASKED },
          hash: 'reports',
        }),
      },
    ],
  },
  {
    date: '2026-12-17',
    tier: SiteChangeTier.MAJOR,
    heading: 'Follow every turn in a report',
    body: 'Open "Who spoke" to follow the debate turn by turn, including when a Member speaks again. On wide screens, the list starts closed. Choose "move to sidebar" to keep it beside the text and see which turn you\'re reading. On smaller screens, open the list from the bar that appears as you scroll. Select a turn to jump to it, and use your browser\'s Back button to return to your place.',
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
    date: '2026-12-17',
    tier: SiteChangeTier.MINOR,
    heading: 'Seats held for part of a term',
    body: 'If a Member won or left a seat partway through a Parliament, the bar in the chart on their page now starts or ends at that point. A footnote explains the change and gives the source.',
    examples: [],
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
    date: '2026-12-16',
    tier: SiteChangeTier.PATCH,
    heading: 'Empty quotation marks on Search',
    body: 'Searching for `""` now gives no matches instead of an error.',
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
    date: '2026-12-13',
    tier: SiteChangeTier.MINOR,
    heading: "Dates in an Act's history",
    body: 'An Act\'s page groups a Bill\'s readings under the date the law or amendment took effect. You can narrow the list to "Readings", "In force", or "Revised editions".',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'CLLTCA2019' },
        }),
      },
    ],
  },
  {
    date: '2026-12-13',
    tier: SiteChangeTier.MINOR,
    heading: 'Links between sittings',
    body: 'Use "Previous sitting" or "Next sitting" at the foot of a sitting page to follow Parliament\'s business from day to day.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-11-03' },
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
    date: '2026-12-12',
    tier: SiteChangeTier.MINOR,
    heading: 'Links to answers and corrections',
    body: 'When a question refers you to another report for the reply, "Answered in" links to that report. "Corrected by" links to a later correction. Look for these links under the report title and in search results.',
    examples: [
      {
        label: 'Answer',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25764' },
        }),
      },
      {
        label: 'Correction',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'ministerial-statement-2952' },
        }),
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
    tier: SiteChangeTier.MINOR,
    heading: "Parliament's reports and minutes",
    body: 'Use the source link under a report or sitting title to open Parliament\'s copy. On sitting pages, "Minutes (Votes and Proceedings)" opens Parliament\'s minutes where available.',
    examples: [
      {
        label: 'Report',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25767' },
        }),
      },
      {
        label: 'Sitting',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-11-04' },
        }),
      },
    ],
  },
  {
    date: '2026-12-11',
    tier: SiteChangeTier.MINOR,
    heading: 'Search questions to a ministry',
    body: 'To look for a subject in questions put to a ministry, open its page and choose "Search questions to this ministry".',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: 'energy-trade-and-industry' },
          hash: 'questions',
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
    date: '2026-12-11',
    tier: SiteChangeTier.PATCH,
    heading: 'Shared links past a language note',
    body: 'You can follow a shared link straight to a paragraph even when the paragraph begins with a note about the language of the speech.',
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
    date: '2026-12-10',
    tier: SiteChangeTier.PATCH,
    heading: 'Who can call for a counted vote',
    body: '"How Parliament works" now says an MP needs support from at least four other MPs to call for a count, while the presiding officer calls one for constitutional amendments.',
    examples: [],
  },
  {
    date: '2026-12-10',
    tier: SiteChangeTier.PATCH,
    heading: 'Full Act codes',
    body: 'The "Title or code" box on Acts now accepts the full code with the year, so `AA2004` finds the Accountants Act 2004.',
    examples: [],
  },
  {
    date: '2026-12-09',
    tier: SiteChangeTier.MINOR,
    heading: 'API guide',
    body: 'On About, follow "API" to see how to search the record and retrieve reports from your own program.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/about', hash: 'site-links-heading' }),
      },
    ],
  },
  {
    date: '2026-12-09',
    tier: SiteChangeTier.PATCH,
    heading: 'Notes on chart bars and squares',
    body: 'When you hover over a bar or square on a chart, the pop-up stays open as you move the pointer onto it.',
    examples: [],
  },
  {
    date: '2026-12-09',
    tier: SiteChangeTier.PATCH,
    heading: 'Names in closed rows in Firefox',
    body: 'In Firefox, names no longer spill across the page when you close a row in an attendance or vote list.',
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
    date: '2026-12-07',
    tier: SiteChangeTier.MINOR,
    heading: 'A guide to Bills, votes, and public spending',
    body: 'The guide "How Parliament works" explains how a Bill becomes law and how MPs vote by voice or ask for a count. It also explains how the Estimates Committee examines the Budget and how the Public Accounts Committee checks what the Government spent.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/about/how-parliament-works' }),
      },
    ],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.MINOR,
    heading: 'The Bill as introduced',
    body: 'To read a Bill as introduced, look for "Bill" on an Act\'s page. In a Bill debate, look for "Bill text as introduced" under "Timeline".',
    examples: [
      {
        label: 'Act page',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'SIRA2024' },
        }),
      },
      {
        label: 'Bill debate',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-667' },
        }),
      },
    ],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.MINOR,
    heading: 'Voice votes in reports',
    body: 'Tap the dotted underline on "Question put, and agreed to." to read about the voice vote. The note explains why there is no count and why some MPs could still have disagreed.',
    examples: [
      {
        label: 'Report',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-667' },
          hash: 's362',
          hashScrollIntoView: false,
        }),
      },
      {
        label: 'Explanation on Coverage',
        options: linkOptions({
          to: '/about/coverage',
          hash: 'question-put-and-agreed-to',
        }),
      },
    ],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: 'Words joined by a slash',
    body: 'Searching for `Muslim` now finds `Malay/Muslim` in the record, and searching for `Malay/Muslim` also finds `Malay-Muslim`.',
    examples: [],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: 'Sitting MP labels and the attendance list',
    body: 'The "Sitting MP" label and the "Sitting MPs" filter now follow Parliament\'s latest attendance list, including MPs marked absent.',
    examples: [],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: 'Report titles in paragraph results',
    body: 'Selecting a report title in "Paragraph matches" now takes you to the first matching paragraph.',
    examples: [],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: "Search within an Act's debates",
    body: 'On Search, your chosen Act stays selected when you change the sort order or search for new words.',
    examples: [],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: 'Paragraph menus on larger touch screens',
    body: 'On tablets and other large touch screens, the buttons beside each paragraph have moved into a three-dot menu, as on phones.',
    examples: [],
  },
  {
    date: '2026-12-07',
    tier: SiteChangeTier.PATCH,
    heading: 'Opening filters on Search',
    body: 'On Search, opening the filters no longer makes an explanation pop up, and clicking a filter name such as "Person" or "Constituency" no longer opens its list of choices.',
    examples: [],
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
    date: '2026-12-06',
    tier: SiteChangeTier.PATCH,
    heading: 'Short bars on office charts',
    body: 'Office charts now group bars that were too short to point to, so you can tap or hover over the group to read the dates.',
    examples: [],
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
    date: '2026-12-05',
    tier: SiteChangeTier.MINOR,
    heading: 'Seats and links in recorded votes',
    body: 'Open a party\'s row in a counted vote to see the seat each MP held that day. Below the first vote chart in a report, "All recorded votes" opens the site\'s full list of recorded votes in Parliament.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-750' },
          hash: 's15',
          hashScrollIntoView: false,
        }),
      },
    ],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.MINOR,
    heading: "Offices on a Member's page",
    body: "When Parliament lists an office for a sitting MP, the title from the latest sitting appears under the MP's name. On any Member's page, follow a ministry link under \"Offices\" to see that Member marked among the ministry's office holders.",
    examples: [
      {
        label: 'Member page',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
        }),
      },
      {
        label: 'Ministry page',
        options: linkOptions({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: 'energy-trade-and-industry' },
          search: { person: 255 },
        }),
      },
    ],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.PATCH,
    heading: 'Gaps in filtered paragraph results',
    body: 'As you scroll through filtered paragraph matches, grey rows no longer flash up and disappear without any new results.',
    examples: [],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.PATCH,
    heading: 'Search links for people without reports',
    body: "A person's page no longer offers to search their speeches when the archive has no reports for them.",
    examples: [],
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
    date: '2026-12-04',
    tier: SiteChangeTier.PATCH,
    heading: 'Links to merged records',
    body: 'If the archive had separate pages for the same person, links to either page now take you to the combined record.',
    examples: [],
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
    body: 'On People, choose "Sitting MPs" under Parliament to see the Members on the latest attendance list, including those marked absent. Names appear under letter headings even when you search by name. Choose "Any constituency" to clear that filter and keep the others.',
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
    date: '2026-12-01',
    tier: SiteChangeTier.MINOR,
    heading: "Report an error on a Member's page",
    body: 'Choose "Report an error" to open an email with the Member\'s page address already filled in.',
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
    date: '2026-11-30',
    tier: SiteChangeTier.MINOR,
    heading: 'Select Committee reports on Bills',
    body: 'On an Act\'s page or in a Bill\'s "Timeline", follow the date beside "Select Committee report" to read the committee\'s findings.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'ISA1967' },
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
    date: '2026-11-21',
    tier: SiteChangeTier.PATCH,
    heading: 'Report links cut short at a hash sign',
    body: 'Older report links now work even if the address was cut short at the # sign.',
    examples: [],
  },
  {
    date: '2026-11-21',
    tier: SiteChangeTier.PATCH,
    heading: 'Report order within a sitting',
    body: 'Sitting pages and search results sorted by date now list reports from the same sitting in the order Parliament printed them.',
    examples: [],
  },
  {
    date: '2026-11-17',
    tier: SiteChangeTier.MINOR,
    heading: "Acts in a Bill's timeline",
    body: 'Open "Timeline" in a Bill debate to see when the law or amendment took effect, where the date is known. Below the main Act, you can expand the list of other Acts the Bill changed.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-375' },
        }),
      },
    ],
  },
  {
    date: '2026-11-17',
    tier: SiteChangeTier.PATCH,
    heading: 'Bills named after Codes, Charters, and Ordinances',
    body: 'A Bill\'s "Timeline" now links to the law it amends even when the law\'s title ends in Code, Charter, or Ordinance.',
    examples: [],
  },
  {
    date: '2026-11-17',
    tier: SiteChangeTier.PATCH,
    heading: "Return to a sitting's year",
    body: 'The "Sittings" link above a sitting\'s date now takes you back to that year in the list.',
    examples: [],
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
    date: '2026-11-14',
    tier: SiteChangeTier.MINOR,
    heading: 'Embed a paragraph on another site',
    body: 'Choose "Embed" beside a paragraph to preview it, then "Copy embed code" to put it on your site.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25767' },
          hash: 's2',
          hashScrollIntoView: false,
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
    date: '2026-11-13',
    tier: SiteChangeTier.MINOR,
    heading: 'Find a constituency by postal code',
    body: 'To look up your constituency by postal code on People or Search, select the small i beside the "Constituency" filter, then choose "Find your constituency".',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people',
          search: { constituency: 'Punggol' },
        }),
      },
    ],
  },
  {
    date: '2026-11-12',
    tier: SiteChangeTier.PATCH,
    heading: 'Quoted words in hyphenated terms',
    body: 'A word in quotes no longer matches part of a hyphenated word.',
    examples: [],
  },
  {
    date: '2026-11-12',
    tier: SiteChangeTier.PATCH,
    heading: 'Highlighting common words',
    body: 'Search no longer highlights common words it ignores, such as `the`.',
    examples: [],
  },
  {
    date: '2026-11-08',
    tier: SiteChangeTier.PATCH,
    heading: 'Zoom on iPhones and links on touch screens',
    body: 'Safari on an iPhone no longer zooms in as you type in the "Person" or "Constituency" filter, and links at the foot of every page are easier to tap on any touch screen.',
    examples: [],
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
    date: '2026-11-07',
    tier: SiteChangeTier.MINOR,
    heading: 'Suggested filters on Search',
    body: "If you type a year last, Search can suggest a date filter. If you include a Member's name, it can offer to look for the remaining words in that Member's speeches.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { person: 255, q: 'trade 2026' },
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
    date: '2026-11-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Who asked a question',
    body: 'Look under the report title to see who asked the question. If another Member read it out, the report names that Member too.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25767' },
        }),
      },
    ],
  },
  {
    date: '2026-11-02',
    tier: SiteChangeTier.PATCH,
    heading: 'Date filters with quoted alternatives',
    body: 'When you join quoted phrases with `OR` and set a date range, Search now returns and ranks all matches within those dates.',
    examples: [],
  },
  {
    date: '2026-11-01',
    tier: SiteChangeTier.MINOR,
    heading: 'Translations on About',
    body: 'On larger screens, the introduction on About now appears in Malay, Chinese, and Tamil as well as English.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/about', hash: 'not-official' }),
      },
    ],
  },
  {
    date: '2026-10-30',
    tier: SiteChangeTier.PATCH,
    heading: 'Punctuation in searches',
    body: 'Search now ignores a dash with a space on each side, treats straight and curly apostrophes alike, and finds names and words written with spaces when you type hyphens.',
    examples: [],
  },
  {
    date: '2026-10-30',
    tier: SiteChangeTier.PATCH,
    heading: 'Ranking searches with quotation marks',
    body: 'When Search sorts results by relevance, every word in a quoted phrase helps decide which matches come first, even `or`.',
    examples: [],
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
    date: '2026-10-29',
    tier: SiteChangeTier.MINOR,
    heading: 'Search again for an exact word',
    body: 'When you search for a word such as `housing`, use "Search with the exact word" below the result count to leave out other forms such as house.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { person: 255, q: 'housing' },
        }),
      },
    ],
  },
  {
    date: '2026-10-29',
    tier: SiteChangeTier.MINOR,
    heading: 'Report totals on sitting pages',
    body: 'Under the date of a sitting, you can now see how many reports it contains.',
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
    date: '2026-10-29',
    tier: SiteChangeTier.MINOR,
    heading: 'Written replies linked to oral answers',
    body: 'From an oral answer, follow "Related written answer" to read a written reply with the same title from the same sitting.',
    examples: [],
  },
  {
    date: '2026-10-29',
    tier: SiteChangeTier.PATCH,
    heading: 'Retry when Search is busy',
    body: 'If Search is busy, it now tries again automatically.',
    examples: [],
  },
  {
    date: '2026-10-26',
    tier: SiteChangeTier.PATCH,
    heading: "Seat links in a Member's chart",
    body: "On the chart of a Member's time in Parliament, Nominated MP and Non-Constituency MP now appear as plain text, and only constituency names link to a search for speeches by seat.",
    examples: [],
  },
  {
    date: '2026-10-26',
    tier: SiteChangeTier.PATCH,
    heading: 'Excluded words after OR',
    body: 'A search for `housing OR -other` now gives the same results as `housing` instead of matching nearly every paragraph.',
    examples: [],
  },
  {
    date: '2026-10-26',
    tier: SiteChangeTier.PATCH,
    heading: 'Keyboard focus on a new page',
    body: 'When you follow a link to the top of a new page, keyboard focus now moves to its heading.',
    examples: [],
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
    date: '2026-10-24',
    tier: SiteChangeTier.PATCH,
    heading: 'Initials and punctuation in names',
    body: 'Search now recognises names typed with titles and initials, such as `Mr Gan K.Y.`, and puts closer matches first.',
    examples: [],
  },
  {
    date: '2026-10-24',
    tier: SiteChangeTier.PATCH,
    heading: 'Hyphens in constituency names',
    body: 'The "Constituency" filter now treats hyphens and spaces alike and tells you when no name matches.',
    examples: [],
  },
  {
    date: '2026-10-24',
    tier: SiteChangeTier.PATCH,
    heading: 'Speeches from the chair',
    body: 'A search by constituency now leaves out what a Member said while presiding over the sitting.',
    examples: [],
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
    date: '2026-10-23',
    tier: SiteChangeTier.MINOR,
    heading: 'Copy a link to a sitting or Member',
    body: 'Use "Copy link" beside the sitting date or a Member\'s name to share the page.',
    examples: [
      {
        label: 'Sitting',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-11-04' },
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
    date: '2026-10-22',
    tier: SiteChangeTier.MINOR,
    heading: 'Sitting MPs in lists and search results',
    body: 'A "Sitting MP" label now appears beside current Members\' names on People, on their own pages, and on Search.',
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
    date: '2026-10-22',
    tier: SiteChangeTier.PATCH,
    heading: 'Names in the "Person" filter',
    body: 'The "Person" filter on Search now lists everyone who matches your other filters.',
    examples: [],
  },
  {
    date: '2026-10-22',
    tier: SiteChangeTier.PATCH,
    heading: 'Matching word forms in reports',
    body: 'Reports now highlight the forms of a word that Search found without marking unrelated words that start with the same letters.',
    examples: [],
  },
  {
    date: '2026-10-20',
    tier: SiteChangeTier.MAJOR,
    heading: 'Open Hansard opens to the public',
    body: "I opened Open Hansard to the public. You can search debates of the Legislative Assembly and Parliament of Singapore since 22 April 1955, browse sittings and reports, and read a Member's speeches.",
    examples: [],
  },
  {
    date: '2026-10-20',
    tier: SiteChangeTier.MINOR,
    heading: 'Member details beside a speech',
    body: "Hover over a Member's name in a report to see their party, seat, and office at the time of the sitting.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-na-25767' },
          hash: 's2',
          hashScrollIntoView: false,
        }),
      },
    ],
  },
  {
    date: '2026-10-20',
    tier: SiteChangeTier.MINOR,
    heading: 'More matching paragraphs in a report',
    body: 'When a report has more matching paragraphs than Search shows at first, you can see how many are left and read more without opening the report.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/search',
          search: { person: 255, q: 'trade' },
        }),
      },
    ],
  },
]
