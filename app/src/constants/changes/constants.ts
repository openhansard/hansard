import { SiteChangeTopic } from '@/constants/changes/enums'
import type { SiteChange } from '@/types/changes/interfaces'
import { linkOptions } from '@tanstack/react-router'

export const SITE_CHANGES: SiteChange[] = [
  {
    date: '2026-12-02',
    topic: SiteChangeTopic.MEMBERS_OF_PARLIAMENT,
    heading: "Filter a Member's reports by type",
    body: 'On a Member\'s page, you can filter "All reports" by report type, such as Motion, Bill or Written answer, to find the reports they spoke in.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '384-desmond-choo' },
        }),
      },
    ],
  },
  {
    date: '2026-12-01',
    topic: SiteChangeTopic.MEMBERS_OF_PARLIAMENT,
    heading: 'Parliamentary career timelines',
    body: "Follow a Member's party affiliations, constituencies and offices across Parliaments in one chart. For each Parliament, it also shows paragraphs spoken, questions asked, Bills spoken on and sittings present and absent.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '101-goh-chok-tong' },
        }),
      },
    ],
  },
  {
    date: '2026-11-30',
    topic: SiteChangeTopic.SEARCH,
    heading: 'Search with wildcards and find nearby words',
    body: 'Search for alternative spellings with wildcards: `organi?ation` finds organisation and organization. Use `#budget` to match that exact word form. To find words near each other, `law /3 order` matches both words up to three words apart in either order.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/search', search: { q: 'organi?ation' } }),
      },
    ],
  },
  {
    date: '2026-11-21',
    topic: SiteChangeTopic.PARLIAMENTARY_RECORDS,
    heading: 'Images and transcribed tables',
    body: 'Report pages include tables, division lists, notes and charts that the Official Report printed as images. Where the archive has a typed copy, the page shows that copy with a "source" link to the image; otherwise, it shows the image itself.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'written-answer-25595' },
        }),
      },
    ],
  },
  {
    date: '2026-11-14',
    topic: SiteChangeTopic.LEGISLATION,
    heading: 'Trace Acts, Bills and their debates',
    body: 'Browse an Act\'s history, including amendments and commencement dates, and open the debates at each Bill reading. On a Bill debate page, the Timeline button links its first, second and third readings and identifies the Act it became or amended. You can also narrow a search to debates on one Act and find the Bills a Member spoke on under the "Bills spoken on" tab on their page.',
    examples: [
      {
        label: 'See an Act',
        options: linkOptions({
          to: '/acts/$ssoCode',
          params: { ssoCode: 'ACRAA2004' },
        }),
      },
      {
        label: 'See a Bill',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'bill-767' },
        }),
      },
    ],
  },
  {
    date: '2026-11-13',
    topic: SiteChangeTopic.SEARCH,
    heading: 'Exclude terms and use legal abbreviations',
    body: 'Exclude words or phrases from a search with `NOT`, as in `housing NOT HDB`. Search also reads legal abbreviations in full, so `s 33B` finds section 33B.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/search', search: { q: 's 33B' } }),
      },
    ],
  },
  {
    date: '2026-11-07',
    topic: SiteChangeTopic.PARLIAMENTARY_RECORDS,
    heading: "Read a sitting's reports in order",
    body: "Each report page links to the previous and next report in the same sitting, so you can follow the sitting's business in order.",
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/reports/$reportSlug',
          params: { reportSlug: 'motion-2759' },
        }),
      },
    ],
  },
  {
    date: '2026-11-06',
    topic: SiteChangeTopic.MEMBERS_OF_PARLIAMENT,
    heading: 'Parliamentary questions by Member',
    body: 'A Member\'s page shows how many parliamentary questions they asked in each Parliament. Choose "Questions asked" to browse the reports containing their questions to ministers, whether asked aloud at Question Time or in writing.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({
          to: '/people/$personSlug',
          params: { personSlug: '399-louis-ng-kok-kwang' },
        }),
      },
    ],
  },
  {
    date: '2026-10-29',
    topic: SiteChangeTopic.SEARCH,
    heading: 'Newest search results first',
    body: 'When you search for words, results appear newest first by default. You can still use Sort to choose relevance or oldest first.',
    examples: [
      {
        label: 'View example',
        options: linkOptions({ to: '/search', search: { q: 'housing' } }),
      },
    ],
  },
  {
    date: '2026-10-27',
    topic: SiteChangeTopic.SITE,
    heading: 'New address for Open Hansard',
    body: 'I moved the site from hansard.fancybinary.sg to openhansard.sg. Every old address redirects to the same page at the new address.',
    examples: [],
  },
]
