import { useGetCoverage } from '@/api/coverage/getCoverage'
import { NoticeErrorCoverage } from '@/components/coverage/NoticeErrorCoverage'
import { SkeletonCoverageHoldings } from '@/components/coverage/SkeletonCoverageHoldings'
import { SkeletonCoverageSummary } from '@/components/coverage/SkeletonCoverageSummary'
import { TextCoverageHoldings } from '@/components/coverage/TextCoverageHoldings'
import { TextCoverageSummary } from '@/components/coverage/TextCoverageSummary'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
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
import {
  ABSENCE_DEFINITION,
  BACKDATED_DEFINITION,
  CONTACT_EMAIL,
  DIVISION_DEFINITION,
  NUMBER_LOCALE,
  OFFICIAL_RECORD_SEARCH_URL,
  PHONE_MEDIA_QUERY,
  QUESTION_DEFINITION,
  QUESTION_PUT_AGREED_DEFINITION,
  QUESTION_PUT_AGREED_LINE,
  RECORDED_VOTE_LABEL,
  RECORDED_VOTE_OFFICIAL_NOTE,
  REVISED_EDITION_DEFINITION,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  SITTING_MP_DEFINITION,
  TEXT_NOT_IN_ARCHIVE_LABEL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  CHECKS_AND_GAPS_URL,
  ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN,
  ERROR_SHARE_TO_PARLIAMENT_ELEVEN,
  HOW_THIS_WAS_BUILT_URL,
  METHODS_ATTRIBUTION_HEADING_ID,
  METHODS_LAST_REVISED,
  METHODS_QUESTIONS_ASKED_TERM_ID,
  METHODS_TERMS_SECTION_ID,
  OFFICE_DATES_DEFINITION,
  SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN,
  SPLIT_SHARE_TO_PARLIAMENT_ELEVEN,
} from '@/constants/coverage/constants'
import {
  REPORT_TYPE_DESCRIPTIONS,
  REPORT_TYPE_GROUPS,
  REPORT_TYPE_LABELS,
} from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useScrollToLinkedSectionOnLoad } from '@/hooks/useScrollToLinkedSectionOnLoad'
import { formatRoundedShare, formatSittingDate } from '@/lib/format'
import { createFileRoute, Link, useLocation } from '@tanstack/react-router'
import { ChevronDown } from 'lucide-react'
import type { ReactNode } from 'react'

const SUBHEADING_ROW_CLASS_NAME = 'pt-4'

const SUBHEADING_CLASS_NAME = 'text-lg font-semibold'

const SUBSECTION_CLASS_NAME = 'space-y-2'

const TERM_LIST_CLASS_NAME = 'max-w-prose'

const TERM_ROW_CLASS_NAME =
  'border-separator flex flex-col gap-1 border-b py-3 last:border-b-0'

const TERM_CLASS_NAME = 'scroll-mt-4 font-medium'

const DEFINITION_CLASS_NAME = 'text-muted-foreground text-sm'

const REPORT_TYPES_FOLD_SUMMARY = 'Report types'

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
        <TextCoverageSummary
          id="about-the-text"
          firstSittingDate={formatSittingDate(coverageData.first_sitting_date)}
          lastSittingDate={formatSittingDate(coverageData.last_sitting_date)}
        />
      )
    }

    function renderHoldings() {
      if (coverage.isLoading) return <SkeletonCoverageHoldings />
      if (coverage.isLoadingError || !coverage.data) return null

      const coverageData = coverage.data
      const linkedSpeechShare = formatRoundedShare(
        coverageData.linked_speech_count,
        coverageData.speech_count
      )

      return (
        <section aria-labelledby="counts" className="space-y-4">
          <HeadingSection
            id="counts"
            name="What the archive holds"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <TextCoverageHoldings
            reportCount={coverageData.report_count.toLocaleString(
              NUMBER_LOCALE
            )}
            sittingCount={coverageData.sitting_count.toLocaleString(
              NUMBER_LOCALE
            )}
            speechCount={coverageData.speech_count.toLocaleString(
              NUMBER_LOCALE
            )}
            personCount={coverageData.person_count.toLocaleString(
              NUMBER_LOCALE
            )}
            linkedSpeechShare={linkedSpeechShare}
          />
        </section>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="What the archive covers"
          titleAction={<ButtonCopyLink path="/about/coverage" />}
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

        <p className="max-w-prose">
          The archive does not include debates of the Legislative Council (1948
          to 1955).
        </p>

        <p className="max-w-prose">
          It also leaves out debates of Malaysia&apos;s House of Representatives
          (1963 to 1965), where fifteen Legislative Assembly members sat during
          those years. Those debates are in Malaysia&apos;s Official Report.
        </p>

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
            . The archive splits the text at each speaker heading so you can
            search individual speeches.
          </p>
          <p className="max-w-prose">
            Where the record names the speaker, the archive links the speech to
            that person. Where it prints only a role such as &quot;Mr
            Speaker&quot; or &quot;The Chairman&quot;, the archive links it to
            whoever held that role at the time, though the name shown can be
            wrong if someone else took over the role and the record doesn&apos;t
            say so. Where it prints neither a name nor a role, the archive
            sometimes works out who spoke from the rest of the report.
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
            AI models compared random paragraphs with Parliament&apos;s text. In
            reports from 1955 to 2011, {ERROR_SHARE_TO_PARLIAMENT_ELEVEN} of
            paragraphs had words under the wrong name, lost or repeated text, or
            events in the chamber shown as speech. Another{' '}
            {SPLIT_SHARE_TO_PARLIAMENT_ELEVEN} were cut in two or had words
            split or joined. For 2011 to 2025, the figures were{' '}
            {ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN} and{' '}
            {SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN}. The checks found none
            of these in the current Parliament.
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
            Most gaps and errors are in reports from before 10 September 2012.
            Some have missing text, or words joined with no space so a search
            can miss them. See the{' '}
            <LinkExternal href={CHECKS_AND_GAPS_URL}>
              full list of checks and known gaps
            </LinkExternal>
            .
          </p>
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
                  {RECORDED_VOTE_LABEL}
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {RECORDED_VOTE_OFFICIAL_NOTE}
                </dd>
                <dd className={DEFINITION_CLASS_NAME}>{DIVISION_DEFINITION}</dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="question-put-and-agreed-to" className={TERM_CLASS_NAME}>
                  {QUESTION_PUT_AGREED_LINE}
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {QUESTION_PUT_AGREED_DEFINITION}
                </dd>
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
                  One member&apos;s place in one Legislative Assembly or
                  Parliament (the term between general elections). Governors,
                  the Yang di-Pertuan Negara (Singapore&apos;s head of state
                  from 1959 to 1965), and Presidents have an entry with no seat
                  for speeches they gave in that role, even if they were members
                  earlier.
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="sitting-mp" className={TERM_CLASS_NAME}>
                  Sitting MP
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  {SITTING_MP_DEFINITION}
                </dd>
              </div>
              <div className={TERM_ROW_CLASS_NAME}>
                <dt id="ex-officio-members" className={TERM_CLASS_NAME}>
                  Ex officio Members
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  Three officials of the colonial government (the Chief
                  Secretary, the Attorney-General, and the Financial Secretary)
                  who sat and could vote in the Legislative Assembly because of
                  the office they held, from 22 April 1955 to 19 March 1959.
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
                <dt id="paired" className={TERM_CLASS_NAME}>
                  Paired
                </dt>
                <dd className={DEFINITION_CLASS_NAME}>
                  Two members agreed that neither would vote, so one could be
                  away without changing the result. They were counted apart from
                  Ayes, Noes, Abstentions, and Absent, and the number counts
                  members, not pairs.
                </dd>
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
