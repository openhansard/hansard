import { ActStatus } from '@/constants/acts/enums'
import { SiteChangeTier } from '@/constants/changes/enums'
import { RecordedVotesTab } from '@/constants/divisions/enums'
import { MinistryList } from '@/constants/ministries/enums'
import {
  PersonDivisionsFilter,
  PersonPutForwardFilter,
  PersonReportFilter,
} from '@/constants/people/enums'
import { ReportType, ReportTypeGroup } from '@/constants/reports/enums'
import { SearchTab } from '@/constants/search/enums'
import type { SiteChange } from '@/types/changes/interfaces'
import { linkOptions } from '@tanstack/react-router'

export const SITE_CHANGES: SiteChange[] = [
  {
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: 'How many people spoke in a report',
    body: 'Report pages now show you how many people spoke, except on written answers. Look at the top, where "Who spoke" appears for two or more.',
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
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: 'Same-day debates in two parts',
    body: 'When a motion (a proposal Parliament decides on) is debated in two parts on the same day, you can now open "Debate timeline" on either report to reach the other.',
    examples: [
      {
        label: 'Towards a Low-carbon Society',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'motion-1792' },
        }),
      },
    ],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: 'Who speaks first in "Debate timeline"',
    body: 'The "Debate timeline" list now shows who speaks first in most parts, so you can tell reports from the same day apart. Open it on a report page when a debate has several parts.',
    examples: [
      {
        label: "September 2025 President's Address debate",
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'president-address-2698' },
        }),
      },
    ],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: 'What happens on a sitting day and how to watch',
    body: 'On "How Parliament works", you can now read what happens on a sitting day and how to watch Parliament online or in person.',
    examples: [
      {
        label: 'How Parliament works',
        options: linkOptions({ to: '/about/how-parliament-works' }),
      },
    ],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: 'Start times on sitting pages',
    body: 'Under the date on a sitting page, you can now see when that sitting began, for sittings from 10 September 2012.',
    examples: [
      {
        label: 'Sitting page',
        options: linkOptions({
          to: '/sittings/$sittingDate',
          params: { sittingDate: '2026-11-04' },
        }),
      },
    ],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.MINOR,
    heading: "See what happened to a Member's motions and proposed changes",
    body: 'On a Member\'s page, the "Put forward" tab now also lists changes they asked Parliament to make to proposed laws and motions. Where the record prints a decision, you can see what happened to their motions and those changes, with links to the record.',
    examples: [],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.PATCH,
    heading: 'Current speaker bar on Budget debates',
    body: 'When you follow a link to a subject in a Budget debate, the bar at the top now names the person who raised it.',
    examples: [],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.PATCH,
    heading: 'Budget debates by ministry on Search',
    body: 'On Search, when you choose a ministry and set "Type" to "Budget", you now find that ministry\'s Budget debates.',
    examples: [],
  },
  {
    date: '2026-12-31',
    tier: SiteChangeTier.PATCH,
    heading: '"Try again" after a site update',
    body: 'If you see "Couldn\'t load this page" after the site is updated, choosing "Try again" now reloads the page and brings it back.',
    examples: [],
  },
  {
    date: '2026-12-27',
    tier: SiteChangeTier.PATCH,
    heading: 'Links at the top of nested pages',
    body: 'The links at the top of a page now let you go back to every list above it, including Sittings on a report, with one link back on a phone.',
    examples: [],
  },
  {
    date: '2026-12-27',
    tier: SiteChangeTier.PATCH,
    heading: 'Back button after switching tabs',
    body: "Switching tabs on a Member's, ministry's, Acts, or Search page no longer adds a step to your browser's Back button, so one press leaves the page.",
    examples: [],
  },
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: "A Member's recorded votes",
    body: 'On a Member\'s page, you can now see counted votes that name them, and any recorded dissents or abstentions from 23 October 2007. Open "Recorded votes" ("Votes" on a phone).',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '255-gan-kim-yong' },
          search: { filter: PersonDivisionsFilter.VOTES },
        }),
      },
    ],
  },
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Dissents and abstentions on Recorded votes',
    body: 'On Recorded votes, the new "Dissents and abstentions" tab lets you browse votes without a count from 23 October 2007 where the record names who disagreed or abstained.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/divisions',
          search: { votes: RecordedVotesTab.DISSENTS },
        }),
      },
    ],
  },
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Table and debate search on Recorded votes',
    body: 'On Recorded votes, you can now browse counted votes in a table and search debates. Select what was voted on (such as "Second reading") to see party and Member votes, where recorded.',
    examples: [
      { label: 'View example', options: linkOptions({ to: '/divisions' }) },
    ],
  },
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Budget debates on ministry pages',
    body: 'On a ministry\'s page, the new "Budget debates" tab lets you browse each year as far back as 1956, with links to that year\'s "Debate overview" and debates.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: 'energy-trade-and-industry' },
          search: { list: MinistryList.BUDGET_DEBATES },
        }),
      },
    ],
  },
  {
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Search within a sitting',
    body: 'On a sitting page, you can now choose "Search this sitting" beside the reports to open Search limited to that day.',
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
    date: '2026-12-26',
    tier: SiteChangeTier.MINOR,
    heading: 'Search finds other spellings of many words',
    body: 'On Search and Recorded votes, labour now finds labor too, and wellbeing finds well-being. If nothing matches, Search can also point out words that appear in no report and sometimes suggest a similar word.',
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
    heading: "Overview page for a ministry's Budget debate",
    body: 'You can now open "Debate overview" at the top of a ministry\'s Budget debate, going back to 1956. The overview shows who spoke, the subjects raised, and the sums voted on, where available.',
    examples: [
      {
        label: 'Ministry of Trade and Industry debate overview, Budget 2026',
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
    heading: 'Jump to a counted vote in a report',
    body: 'On a report page, you can now jump to a counted vote by opening the gold label at the top, such as "Recorded vote" or "2 recorded votes". Use your browser\'s Back button to return.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-750' },
        }),
      },
    ],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MINOR,
    heading: 'Links to other lists on Sittings, People, and Ministries',
    body: 'You can now open Recorded votes and Budgets from the Sittings page, Ministries and Seats from the People page, and Organisations from the Ministries page.',
    examples: [],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MINOR,
    heading: 'Budget page links on reports and Search',
    body: "Reports on Budget debates and proposed laws approving the Budget now link to that year's Budget page at the top. Searching just `budget 2024` with no filters also links you there.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'budget-2894' },
        }),
      },
    ],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.MINOR,
    heading: 'Topic headings in Budget debates',
    body: 'Reports for ministry Budget debates from 2012 to 2026 now show printed topic headings, and you can search for them.',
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
    body: 'Each year since 1956 now has a Budget page where you can follow the speech, debates, and amounts voted on where printed.',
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
    date: '2026-12-25',
    tier: SiteChangeTier.PATCH,
    heading: 'Same-day reading order for proposed laws',
    body: "A law's page, \"Bill timeline\", and a Member's page now list a proposed law's same-day reports in the order Parliament printed them.",
    examples: [],
  },
  {
    date: '2026-12-25',
    tier: SiteChangeTier.PATCH,
    heading: 'Voice-vote note after counted votes',
    body: 'On report pages, the note on "Question put, and agreed to." explaining why some votes have no count no longer appears straight after a counted vote.',
    examples: [],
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
    heading: 'Whole reports when no paragraph matches',
    body: 'If no single paragraph has all your words, Search now shows the whole reports that match best and explains why.',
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
    body: 'Some searches that used to stop before finishing, including common phrases in quotes, now return results.',
    examples: [],
  },
  {
    date: '2026-12-23',
    tier: SiteChangeTier.MINOR,
    heading: 'Stages of proposed laws on Search',
    body: 'On Search, a report on a proposed law now says whether it covers the first, second, or third reading, the three stages of passing a law.',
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
    body: 'On Search\'s "Report matches" tab, reports that include more of your words now appear higher in your results.',
    examples: [],
  },
  {
    date: '2026-12-22',
    tier: SiteChangeTier.MINOR,
    heading: 'Debates over several sittings',
    body: 'When a debate runs over several sittings, open "Debate timeline" to go to another day\'s report. This works for debates on motions, ministerial statements, the President\'s Address, and the Budget Statement.',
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
    heading: 'Laws no longer in force',
    body: 'On the Acts page, choose "No longer in force" to find laws that no longer apply and search their debates.',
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
    heading: "Open Hansard's first financial statement",
    body: '"Support the site" now says Open Hansard will publish its first financial statement in January 2028.',
    examples: [],
  },
  {
    date: '2026-12-21',
    tier: SiteChangeTier.MINOR,
    heading: 'See what a Member brought to Parliament',
    body: 'A Member\'s page now has a "Put forward" tab listing the proposed laws, petitions, and other items they brought to Parliament.',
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
    heading: 'Follow every speech in a report',
    body: 'On reports with several speakers, open "Who spoke" to see every speech in order, including when a Member speaks again. Select any name to jump to that speech, and use your browser\'s Back button to return.',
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
    heading: 'Members who joined or left partway through a term',
    body: "On a Member's page, their career timeline now shows you when they joined or left partway through a term.",
    examples: [],
  },
  {
    date: '2026-12-16',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse organisations by ministry',
    body: "On the new Organisations page, you can browse organisations under each ministry and search Parliament's records for them.",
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
    body: 'When you search for initials of two to five letters in quotes, such as `"MOH"`, Search now matches capital letters only.',
    examples: [],
  },
  {
    date: '2026-12-16',
    tier: SiteChangeTier.PATCH,
    heading: 'Empty quotation marks on Search',
    body: 'Searching for empty quotation marks (`""`) now shows no matches instead of an error.',
    examples: [],
  },
  {
    date: '2026-12-14',
    tier: SiteChangeTier.MINOR,
    heading: 'Browse questions to ministries',
    body: 'Ministry pages now list questions asked to each ministry by sitting date, newest first, including written answers and questions under former names.',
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
    heading: "Filter a law's history",
    body: "On a law's page, you can now narrow its history to its stages in Parliament, the dates it took effect, or its revised editions.",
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
    heading: 'Use Open Hansard with an AI assistant',
    body: "You can now let an AI tool, such as ChatGPT or Claude, search debates, read reports, follow a law's history, and check a Member's record for you. The new AI assistants page has step-by-step instructions and example questions to get started. It is free, needs no account or password, and only reads public records.",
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
    body: 'A shared link to a paragraph now takes you straight to it even when the paragraph starts with a note saying which language the speech was in.',
    examples: [],
  },
  {
    date: '2026-12-10',
    tier: SiteChangeTier.MAJOR,
    heading: 'Search whole reports',
    body: 'On Search, you can now look through the whole text of a report, not only its title. Choose the "Report matches" tab to see those results.',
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
    body: '"How Parliament works" now explains that an MP needs at least four other MPs to back a call for a counted vote.',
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
    heading: 'Use the record in your own program',
    body: "A new guide, linked from the About page, shows how you can search and fetch Parliament's records using your own computer program.",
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
    heading: 'See the Members at the start of each term',
    body: 'Each term since 1955 now has a page showing its Members by party at the first meeting. On any sitting or report page, select the term, such as "Parliament 15".',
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
    body: "You can now browse the Legislative Assembly, Singapore's law-making body before Parliament, by its three elected terms (1955 to 1959, 1959 to 1963, and 1963 to 1965). Lee Kuan Yew's page shows a separate column for each of those terms.",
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
    body: 'The guide "How Parliament works" explains how a proposed law becomes law, how MPs vote, and how groups of MPs check the Budget and what the Government spent.',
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
    heading: 'Read the first version of a proposed law',
    body: 'You can now read the first version of a proposed law, called a Bill. Look for "Bill" on a law\'s page, or "Bill text as introduced" under "Bill timeline" in the debate.',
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
    heading: 'Why some votes have no count',
    body: 'When Members decide something by voice, no votes are counted. In reports, you can now tap "Question put, and agreed to." to read why.',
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
    date: '2026-12-06',
    tier: SiteChangeTier.MINOR,
    heading: 'Filter Search by ministry',
    body: 'On Search, you can use the Ministry filter to see only the questions asked to one ministry.',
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
    heading: 'Links to mentioned and related reports',
    body: 'When one report mentions another report by title, that title now links straight to it. Report pages also show links below the text, such as "Related" and "Corrected by", for corrections and other reports on the same matter.',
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
    body: 'For sittings from 10 September 2012 onwards, report and sitting pages now list "Attached files" by their printed titles. Small raised numbers in the text and beside report titles link straight to each file.',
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
    body: "In the attendance list on a sitting page, an absent Member now has a gold square if Parliament's record notes they had permission to be absent that day. Hover over or tap the square to see the Member's name and that note.",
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
    heading: 'What Members were voting on',
    body: "Reports now show the question Members were voting on in a recorded vote, where Parliament's record prints it, unless the report is about a proposed law.",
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
    body: 'Charts showing government and parliamentary posts now group very short bars together, so you can tap or hover over the group to read the dates.',
    examples: [],
  },
  {
    date: '2026-12-05',
    tier: SiteChangeTier.MINOR,
    heading: 'Attendance and report lists on sitting pages',
    body: 'Each sitting page now shows who was present and absent above the reports. Select any Member to see their party, constituency, and post that day.',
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
    body: 'The Sittings page now lists every sitting day back to 1955 by year, newest first, and lets you jump straight to any year. Each day shows its date and its first three report titles, followed by how many more that day holds.',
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
    heading: 'Constituencies and roles in report votes',
    body: "In a report's vote chart, you can now open a party's row to see each Member's constituency or role that day.",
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
    heading: 'Government and parliamentary titles on Member pages',
    body: "A current MP's page now shows any post Parliament lists for them, such as Minister. On any Member's page, you can open the page of a ministry they held a post in.",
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
    heading: 'Search links for people without reports',
    body: "A person's page no longer offers to search their speeches when the archive has no reports for them.",
    examples: [],
  },
  {
    date: '2026-12-04',
    tier: SiteChangeTier.MINOR,
    heading: 'Who spoke in a report',
    body: 'Reports with several speakers now have a "Who spoke" button at the top. Open it to see Members in the order they first spoke and jump straight to their first paragraph.',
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
    heading: 'Recorded vote tags on report lists',
    body: 'Report lists on sitting pages, Member pages, and Search now mark reports that include a recorded vote with a gold "Recorded vote" tag. Tap the tag, or any term with a dotted underline, to read what it means, including on a phone.',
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
    heading: 'Find current MPs on the People page',
    body: 'On the People page, you can now filter to show only current MPs by choosing "Sitting MPs" under Parliament. The list follows Parliament\'s latest attendance record, including MPs marked absent.',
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
    body: "In a report, a chart under the vote count now shows how each party voted, where names are recorded. You can open a party's row to see the Members' names.",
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
    heading: 'Browse ministries and who held posts in them',
    body: 'Each ministry now has a page where you can see who has held government posts in it across terms, including under former names. Open Ministries from the People page to browse them.',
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
    body: "A new chart on each Member's page shows their parties, constituencies, and government or parliamentary posts across each term. It also shows how many paragraphs they spoke, questions they asked, proposed laws they spoke on, and sittings they attended or missed.",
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
    heading: 'Committee reports on proposed laws',
    body: 'You can now read what a Select Committee, a group of Members asked to study a proposed law, found. On a law\'s page, follow the date beside "Select Committee report".',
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
    heading: 'Tables and charts in reports',
    body: 'Report pages now let you see tables, charts, and vote lists Parliament published as images, with typed copies where available.',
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
    heading: "Dates and other laws in a debate's timeline",
    body: 'In a debate on a proposed law, "Bill timeline" now shows when the law or change took effect, where the date is known. You can also open a list of any other laws it changed.',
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
    heading: "Return to a sitting's year",
    body: 'The "Sittings" link above a sitting\'s date now takes you back to that year in the list.',
    examples: [],
  },
  {
    date: '2026-11-14',
    tier: SiteChangeTier.MAJOR,
    heading: 'Follow a law and its debates',
    body: "You can now follow a law's history on its own page, see its changes and when it took effect, and read the debates from when it was proposed.",
    examples: [
      {
        label: 'See a law',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'CLLTCA2019' },
        }),
      },
      {
        label: 'See a proposed law',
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
    heading: 'Leave words out of a search',
    body: 'On Search, you can now leave words out by typing `NOT` before them, such as `housing NOT HDB`.',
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
    body: 'Searching for a word in quotes, such as `"long"`, no longer matches it inside a hyphenated word like long-term.',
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
    body: "If you type a year at the end of your search, Search can now suggest narrowing results by date. If you include a Member's name, it can offer to search for your other words in that Member's speeches.",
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
    heading: 'Links from spoken answers to written answers',
    body: "On a spoken answer's page, you now see a link to a written answer with the same title from that day, if there is one.",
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
    heading: 'Keyboard focus on a new page',
    body: 'If you move around the site with the Tab key instead of a mouse, a new page now starts you at its main heading.',
    examples: [],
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
    body: 'You can now find Members by constituency on the People page, or use Search to read speeches they gave while representing a constituency.',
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
    body: 'Reports now highlight only the word you searched for and its related forms, not other words that happen to start with the same letters.',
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
    body: "Hover over a Member's name in a report to see their party, constituency, and post at the time of the sitting, where they had one.",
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
    heading: 'Read extra paragraphs on Search',
    body: 'On Search, you can now see how many more paragraphs match in a report and read them without opening it.',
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
