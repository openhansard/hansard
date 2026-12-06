import { useGetCoverage } from '@/api/coverage/getCoverage'
import { NoticeErrorCoverage } from '@/components/coverage/NoticeErrorCoverage'
import { SkeletonCoverageSection } from '@/components/coverage/SkeletonCoverageSection'
import { SkeletonCoverageSummary } from '@/components/coverage/SkeletonCoverageSummary'
import { TableCoverageCounts } from '@/components/coverage/TableCoverageCounts'
import { TableCoverageYears } from '@/components/coverage/TableCoverageYears'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { POLICIES_NAMES_SECTION_ID } from '@/constants/about/constants'
import { ACT_SOURCE_NAME } from '@/constants/acts/constants'
import {
  ABSENCE_DEFINITION,
  BACKDATED_DEFINITION,
  CONTACT_EMAIL,
  DIVISION_DEFINITION,
  NUMBER_LOCALE,
  OFFICIAL_RECORD_SEARCH_URL,
  PHONE_MEDIA_QUERY,
  QUESTION_DEFINITION,
  REVISED_EDITION_DEFINITION,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  TEXT_NOT_IN_ARCHIVE_LABEL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  CORRECTIONS_LOG_URL,
  DATA_LOSS_REGISTER_URL,
  ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN,
  ERROR_SHARE_TO_PARLIAMENT_ELEVEN,
  HOW_THIS_WAS_BUILT_URL,
  METHODS_ANNEX_SECTION_ID,
  METHODS_ATTRIBUTION_HEADING_ID,
  METHODS_LAST_REVISED,
  METHODS_QUESTIONS_ASKED_TERM_ID,
  METHODS_TERMS_SECTION_ID,
  OFFICE_DATES_DEFINITION,
  SCRAPER_REPORTS_URL,
} from '@/constants/coverage/constants'
import {
  LOST_CHARACTER,
  REPORT_TYPE_DESCRIPTIONS,
  REPORT_TYPE_GROUPS,
  REPORT_TYPE_LABELS,
} from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useScrollToLinkedSectionOnLoad } from '@/hooks/useScrollToLinkedSectionOnLoad'
import { formatSittingDate } from '@/lib/format'
import { createFileRoute, Link, useLocation } from '@tanstack/react-router'
import { ChevronDown } from 'lucide-react'
import type { ReactNode } from 'react'

const SUBHEADING_ROW_CLASS_NAME = 'pt-4'

const SUBHEADING_CLASS_NAME = 'text-lg font-semibold'

const SUBSECTION_CLASS_NAME = 'space-y-2'

const GAP_LIST_CLASS_NAME = 'max-w-prose list-disc space-y-2 pl-5'

const COUNTS_SKELETON_ROW_COUNT = 9

const YEARS_SKELETON_ROW_COUNT = 72

const HOLDINGS_SKELETON_PARAGRAPHS = [{ wideLineCount: 3, phoneLineCount: 5 }]

const ANNEX_SKELETON_PARAGRAPHS = [
  { wideLineCount: 2, phoneLineCount: 4 },
  { wideLineCount: 2, phoneLineCount: 3 },
]

const TERM_LIST_CLASS_NAME = 'max-w-prose'

const TERM_ROW_CLASS_NAME =
  'border-separator flex flex-col gap-1 border-b py-3 last:border-b-0'

const TERM_CLASS_NAME = 'scroll-mt-4 font-medium'

const DEFINITION_CLASS_NAME = 'text-muted-foreground text-sm'

const REPORT_TYPES_FOLD_SUMMARY = 'Report types'

const YEARS_FOLD_SUMMARY = 'Counts by year'

const YEARS_SECTION_ID = 'years'

export const Route = createFileRoute('/about/coverage/')({
  component: function PageCoverage() {
    useDocumentTitle('Coverage')
    const coverage = useGetCoverage()
    useScrollToLinkedSectionOnLoad(coverage.isLoading)
    const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
    const hash = useLocation({ select: (location) => location.hash })
    const reportTypeCount = Object.keys(
      REPORT_TYPE_DESCRIPTIONS
    ).length.toLocaleString(NUMBER_LOCALE)

    function renderFoldedOnPhone(
      summary: string,
      sectionIds: readonly string[],
      content: ReactNode
    ) {
      if (!isPhone) return content
      return (
        <details
          open={sectionIds.includes(hash)}
          className="group border-separator border-t pt-3"
        >
          <summary className="focus-visible:outline-ring flex w-fit cursor-pointer list-none items-center gap-2 rounded-sm text-sm outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid [&::-webkit-details-marker]:hidden">
            {summary}
            <ChevronDown
              aria-hidden="true"
              className="text-muted-foreground size-4 shrink-0 transition-transform duration-200 group-open:rotate-180"
            />
          </summary>
          <div className="mt-4 space-y-4">{content}</div>
        </details>
      )
    }

    function renderReportTypeLink(reportType: ReportType) {
      return (
        <Link
          to="/about/coverage"
          hash={reportType}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          {REPORT_TYPE_LABELS[reportType]}
        </Link>
      )
    }

    function retryCoverage() {
      void coverage.refetch()
    }

    function renderSummary() {
      if (coverage.isLoading) return <SkeletonCoverageSummary />
      if (coverage.isLoadingError || !coverage.data) {
        return (
          <NoticeErrorCoverage
            onRetry={retryCoverage}
            isRetrying={coverage.isRefetching}
          />
        )
      }

      const coverageData = coverage.data
      if (
        coverageData.first_sitting_date === null ||
        coverageData.last_sitting_date === null
      )
        return null

      return (
        <p id="about-the-text" className="max-w-prose">
          The archive covers debates of the Legislative Assembly and Parliament
          from {formatSittingDate(coverageData.first_sitting_date)} to{' '}
          {formatSittingDate(coverageData.last_sitting_date)}. It copies text
          from Parliament&apos;s Official Report.
        </p>
      )
    }

    function renderHoldings() {
      if (coverage.isLoading)
        return (
          <SkeletonCoverageSection
            tableRowCount={0}
            yearsRowCount={0}
            paragraphs={HOLDINGS_SKELETON_PARAGRAPHS}
          />
        )
      if (coverage.isLoadingError || !coverage.data) return null

      const coverageData = coverage.data
      const linkedSpeechShare = (
        coverageData.linked_speech_count / coverageData.speech_count
      ).toLocaleString(NUMBER_LOCALE, {
        style: 'percent',
        maximumFractionDigits: 0,
      })

      return (
        <section aria-labelledby="counts" className="space-y-4">
          <HeadingSection
            id="counts"
            name="What the archive holds"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The archive includes{' '}
            {coverageData.report_count.toLocaleString(NUMBER_LOCALE)} reports
            from {coverageData.sitting_count.toLocaleString(NUMBER_LOCALE)}{' '}
            sittings, {coverageData.speech_count.toLocaleString(NUMBER_LOCALE)}{' '}
            paragraphs, and{' '}
            {coverageData.person_count.toLocaleString(NUMBER_LOCALE)} people. It
            credits about {linkedSpeechShare} of these paragraphs to a named
            person. See the{' '}
            <Link
              to="/about/coverage"
              hash={METHODS_ANNEX_SECTION_ID}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              full counts and counts by year
            </Link>
            .
          </p>
        </section>
      )
    }

    function renderAnnex() {
      if (coverage.isLoading)
        return (
          <SkeletonCoverageSection
            tableRowCount={COUNTS_SKELETON_ROW_COUNT}
            yearsRowCount={YEARS_SKELETON_ROW_COUNT}
            paragraphs={ANNEX_SKELETON_PARAGRAPHS}
          />
        )
      if (coverage.isLoadingError || !coverage.data) return null

      const coverageData = coverage.data

      return (
        <section
          aria-labelledby={METHODS_ANNEX_SECTION_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={METHODS_ANNEX_SECTION_ID}
            name="Full counts"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I haven&apos;t checked these counts one by one against
            Parliament&apos;s record. An attendance record is one name on a
            sitting&apos;s list of who attended.
          </p>
          <p className="max-w-prose">
            People and membership counts include Governors and Presidents, whose
            entries as heads of state carry no seat.
          </p>
          <TableCoverageCounts coverage={coverageData} />
          {coverageData.first_sitting_date !== null &&
            coverageData.last_sitting_date !== null &&
            renderFoldedOnPhone(
              YEARS_FOLD_SUMMARY,
              [YEARS_SECTION_ID],
              <>
                <HeadingSection
                  id={YEARS_SECTION_ID}
                  name="By year"
                  level="h3"
                  className={SUBHEADING_ROW_CLASS_NAME}
                  headingClassName={SUBHEADING_CLASS_NAME}
                />
                <TableCoverageYears
                  years={coverageData.years}
                  firstSittingDate={coverageData.first_sitting_date}
                  lastSittingDate={coverageData.last_sitting_date}
                />
              </>
            )}
        </section>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="What the archive covers"
          breadcrumb={
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/">Home</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/about">About</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbPage>Coverage</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        {renderSummary()}

        {renderHoldings()}

        <section aria-labelledby="text-gathered" className="space-y-4">
          <HeadingSection
            id="text-gathered"
            name="How the archive was made"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The archive copies its text from the{' '}
            <LinkExternal href={OFFICIAL_RECORD_SEARCH_URL}>
              Official Report
            </LinkExternal>
            , the written record Parliament publishes on its website. The
            archive splits the text at each name or role before a speech into
            speeches you can search.
          </p>
          <p className="max-w-prose">
            The archive identifies speakers in two ways. First, it credits named
            speakers directly. Second, for a role such as &quot;Mr Speaker&quot;
            or &quot;The Chairman&quot;, the archive credits whoever held that
            role at the time. If the role changed hands without a note in the
            record, that credit can be wrong.
          </p>
          <p className="max-w-prose">
            <LinkExternal href={HOW_THIS_WAS_BUILT_URL}>
              How this was built
            </LinkExternal>{' '}
            explains the tools I used and how the work ran.
          </p>
        </section>

        <section
          aria-labelledby={METHODS_ATTRIBUTION_HEADING_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={METHODS_ATTRIBUTION_HEADING_ID}
            name="How accurate it is"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Random checks found mistakes in {ERROR_SHARE_TO_PARLIAMENT_ELEVEN}{' '}
            of paragraphs in reports from 1955 to 2011, and{' '}
            {ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN} in reports from 2011 to
            2025. The checks found none in the paragraphs checked from the
            current Parliament. They cover only part of the archive, so they can
            miss mistakes, including in the current Parliament.
          </p>
          <p className="max-w-prose">
            Checks against Parliament&apos;s text looked for three kinds of
            mistake: words credited to the wrong person, text lost or repeated,
            and events in the debating chamber shown as someone&apos;s words.
          </p>
          <p className="max-w-prose">
            The{' '}
            <LinkExternal href={SCRAPER_REPORTS_URL}>
              check reports
            </LinkExternal>{' '}
            give the findings. The{' '}
            <LinkExternal href={CORRECTIONS_LOG_URL}>
              corrections log
            </LinkExternal>{' '}
            lists every mistake I&apos;ve fixed. The{' '}
            <LinkExternal href={DATA_LOSS_REGISTER_URL}>
              data-loss register
            </LinkExternal>{' '}
            lists what the archive changes or leaves out when copying
            Parliament&apos;s text.
          </p>
        </section>

        <section aria-labelledby="gaps" className="space-y-4">
          <HeadingSection
            id="gaps"
            name="What's missing or could be wrong"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Most gaps and errors affect reports before 10 September 2012, when
            Parliament&apos;s website moved to a newer system.
          </p>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="missing-text"
              name="Missing or damaged text"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <p className="max-w-prose">Text has four known problems:</p>
            <ul className={GAP_LIST_CLASS_NAME}>
              <li>
                Report pages leave out text outside speeches, such as headings
                and lines before the first speaker. This is about 1.2% of the
                text from before 10 September 2012.
              </li>
              <li>
                In 149 reports from before that date, words run together, so a
                search for either word can miss the passage.
              </li>
              <li>
                Parliament&apos;s copy of some older reports lost characters,
                mostly fractions such as ½ and ¾. The archive shows{' '}
                {LOST_CHARACTER} for each unknown character.
              </li>
              <li>
                Parliament&apos;s copy of some older reports misreads letters in
                office titles. These titles appear in about 70 of 1,519 bars
                showing offices held on Member pages, from 1957 to 2006. The
                attendance list of 27 March 1985, for example, reads &quot;Prime
                Ministdr&quot; for Lee Kuan Yew; the sittings before and after
                read &quot;Prime Minister&quot;.
              </li>
            </ul>
          </div>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="who-spoke"
              name="Speakers and people"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <p className="max-w-prose">
              Paragraph credits and members&apos; parties have three limits:
            </p>
            <ul className={GAP_LIST_CLASS_NAME}>
              <li>
                About 9,000 paragraphs say &quot;The Chairman&quot; without a
                name, so the archive can&apos;t credit them to a person.
              </li>
              <li>
                19 reports keep paragraph breaks and speaker credits from an
                older program because fixes or decisions are needed, or to keep
                corrections made by hand. These can differ from what the newer
                version would give; Parliament&apos;s reports are unchanged.
              </li>
              <li>
                A member&apos;s party change during a Parliament shows only with
                a note beside the party, under the{' '}
                <Link
                  to="/about/policies"
                  hash={POLICIES_NAMES_SECTION_ID}
                  className={UNDERLINED_LINK_CLASS_NAME}
                >
                  party-recording rule
                </Link>
                .
              </li>
            </ul>
          </div>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="incomplete-details"
              name="Reports and laws"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <p className="max-w-prose">Reports and laws have four limits:</p>
            <ul className={GAP_LIST_CLASS_NAME}>
              <li>
                Attachments such as planned spending lists sometimes have the
                type &quot;{REPORT_TYPE_LABELS[ReportType.SPEAKER]}&quot;, for
                statements by the presiding officer, the person running the
                sitting.
              </li>
              <li>
                Links from 526 Acts to their Bills use copies of{' '}
                {ACT_SOURCE_NAME} taken on 13 November 2026. Changes made after
                that date aren&apos;t listed.
              </li>
              <li>
                As of 30 November 2026, Parliament&apos;s online list lacks at
                least two Select Committee reports that the debates show were
                presented. Bill timelines use that list, so a missing
                &quot;Select Committee report&quot; row doesn&apos;t mean the
                committee never reported.
              </li>
              <li>
                The site lists attached files only for sittings from 10
                September 2012 onwards. Some older reports had attached files
                that the site doesn&apos;t list.
              </li>
            </ul>
          </div>
        </section>

        <section
          aria-labelledby={METHODS_TERMS_SECTION_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={METHODS_TERMS_SECTION_ID}
            name="Terms"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            These are the archive&apos;s words for its records and its{' '}
            {reportTypeCount} types of report.
          </p>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="record"
              name="The record"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <dl className={TERM_LIST_CLASS_NAME}>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="sitting" className={TERM_CLASS_NAME}>
                  Sitting
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>A day Parliament met.</dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="report" className={TERM_CLASS_NAME}>
                  Report
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  One piece of business in a sitting, such as a question and its
                  answer, or one stage of a Bill.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="paragraph" className={TERM_CLASS_NAME}>
                  Paragraph
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  One paragraph as Parliament&apos;s record prints it.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="speech" className={TERM_CLASS_NAME}>
                  Speech
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  One or more paragraphs by one person.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="parliamentary-question" className={TERM_CLASS_NAME}>
                  Parliamentary question (PQ)
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  A question a member asks a minister. Members ask aloud at
                  Question Time or in writing. Question Time is the part of a
                  sitting set aside for questions. Three report types hold a
                  question and its answer:{' '}
                  {renderReportTypeLink(ReportType.ORAL_ANSWER)},{' '}
                  {renderReportTypeLink(ReportType.WRITTEN_ANSWER)}, and{' '}
                  {renderReportTypeLink(ReportType.WRITTEN_ANSWER_NA)}.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="division" className={TERM_CLASS_NAME}>
                  Division
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>{DIVISION_DEFINITION}</dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="text-not-in-this-archive" className={TERM_CLASS_NAME}>
                  {TEXT_NOT_IN_ARCHIVE_LABEL}
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  Parliament&apos;s website lists the report, but the archive
                  couldn&apos;t get its text. Only the title and details are
                  here.
                </dd>
              </div>
            </dl>
          </div>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="people"
              name="People"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <dl className={TERM_LIST_CLASS_NAME}>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="person" className={TERM_CLASS_NAME}>
                  Person
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  One person in the archive, counted once however long they
                  served.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="membership" className={TERM_CLASS_NAME}>
                  Membership
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  One person&apos;s entry for one Parliament, the term between
                  general elections. It lists a member&apos;s seat; Governors
                  and Presidents have entries without seats to credit their
                  speeches, including those who previously held seats.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="speaker-label" className={TERM_CLASS_NAME}>
                  Speaker label
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  The name or role Parliament&apos;s record prints before a
                  speech to say who spoke.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="presiding-officer" className={TERM_CLASS_NAME}>
                  Presiding officer
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  The person running the sitting.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="office-dates" className={TERM_CLASS_NAME}>
                  Office dates
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {OFFICE_DATES_DEFINITION}
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="absent" className={TERM_CLASS_NAME}>
                  Absent
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>{ABSENCE_DEFINITION}</dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt
                  id={METHODS_QUESTIONS_ASKED_TERM_ID}
                  className={TERM_CLASS_NAME}
                >
                  Questions asked
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>{QUESTION_DEFINITION}</dd>
              </div>
            </dl>
          </div>
          <div className={SUBSECTION_CLASS_NAME}>
            <HeadingSection
              id="acts"
              name="Acts"
              level="h3"
              className={SUBHEADING_ROW_CLASS_NAME}
              headingClassName={SUBHEADING_CLASS_NAME}
            />
            <dl className={TERM_LIST_CLASS_NAME}>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="revised-edition" className={TERM_CLASS_NAME}>
                  Revised Edition
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {REVISED_EDITION_DEFINITION}
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="backdated" className={TERM_CLASS_NAME}>
                  Backdated
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {BACKDATED_DEFINITION}
                </dd>
              </div>
            </dl>
          </div>
          {renderFoldedOnPhone(
            `${REPORT_TYPES_FOLD_SUMMARY} (${reportTypeCount})`,
            REPORT_TYPE_GROUPS.flatMap((group) => [
              group.id,
              ...group.reportTypes,
            ]),
            REPORT_TYPE_GROUPS.map((group) => (
              <div key={group.id} className={SUBSECTION_CLASS_NAME}>
                <HeadingSection
                  id={group.id}
                  name={group.heading}
                  level="h3"
                  className={SUBHEADING_ROW_CLASS_NAME}
                  headingClassName={SUBHEADING_CLASS_NAME}
                />
                <dl className={TERM_LIST_CLASS_NAME}>
                  {group.reportTypes.map((reportType) => (
                    <div key={reportType} className={TERM_ROW_CLASS_NAME}>
                      <dt id={reportType} className={TERM_CLASS_NAME}>
                        {REPORT_TYPE_LABELS[reportType]}
                      </dt>
                      <dd className={DEFINITION_CLASS_NAME}>
                        {REPORT_TYPE_DESCRIPTIONS[reportType]}
                      </dd>
                    </div>
                  ))}
                </dl>
              </div>
            ))
          )}
        </section>

        {renderAnnex()}

        <div className="border-separator text-muted-foreground space-y-2 border-t pt-4 text-sm">
          <p>Last revised {formatSittingDate(METHODS_LAST_REVISED)}.</p>
          {CONTACT_EMAIL && (
            <p>
              To report an error, email{' '}
              <a
                href={`mailto:${CONTACT_EMAIL}`}
                className={UNDERLINED_LINK_CLASS_NAME}
              >
                {CONTACT_EMAIL}
              </a>
              .
            </p>
          )}
          <p>
            <Link to="/support" className={UNDERLINED_LINK_CLASS_NAME}>
              Support the site
            </Link>
          </p>
        </div>
      </div>
    )
  },
})
