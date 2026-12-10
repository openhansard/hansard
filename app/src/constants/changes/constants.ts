import { ActsIndexTab } from '@/constants/acts/enums'
import { ReportType } from '@/constants/reports/enums'
import type { SiteChange } from '@/types/changes/interfaces'
import { linkOptions } from '@tanstack/react-router'

export const SITE_CHANGES: SiteChange[] = [
  {
    date: '2026-12-07',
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
    date: '2026-12-04',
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
    date: '2026-12-03',
    heading: 'Browse Acts by year',
    body: 'The "By year" tab on Acts lists Acts by the year in their title, newest first. You can filter the table by title and open an Act\'s page from its row.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/acts',
          search: { view: ActsIndexTab.BY_YEAR },
        }),
      },
    ],
  },
  {
    date: '2026-12-02',
    heading: 'Browse ministries and their office holders',
    body: 'Open Ministries from the site navigation to browse the index and see who holds each office today. Each ministry has a page showing its office holders across Parliaments. Where a ministry has changed name, the chart shows its earlier names as printed in the record.',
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
    heading: 'Print reports and sitting pages',
    body: "Report and sitting pages now print without the menus and buttons. The printout shows the page's web address at the foot, so you can find it online again.",
    examples: [],
  },
  {
    date: '2026-12-02',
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
    date: '2026-12-01',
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
    heading: 'Column numbers in reports and citations',
    body: 'Older reports show printed column numbers where the archive has them, and Copy citation includes the column number for a paragraph. On a report page, turn on Column numbers under Appearance to see the numbers beside the text.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: {
            reportSlug: '00004819-WA.00004598-WA_1',
          },
        }),
      },
    ],
  },
  {
    date: '2026-10-24',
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
    date: '2026-10-22',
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
    date: '2026-10-21',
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
    date: '2026-10-20',
    heading: 'Open Hansard opens to the public',
    body: "I opened Open Hansard to the public. You can search debates of the Legislative Assembly and Parliament of Singapore since 22 April 1955, browse sittings and reports, and read a Member's speeches.",
    examples: [],
  },
]
