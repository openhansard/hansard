import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type { GetReportResponse } from '@/api/reports/getReport'
import type { ReportLinkData } from '@/api/reports/getReportLinks'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { BreadcrumbReport } from '@/components/reports/BreadcrumbReport'
import { ButtonCopyCitation } from '@/components/reports/ButtonCopyCitation'
import { ButtonWhoSpoke } from '@/components/reports/ButtonWhoSpoke'
import { ListReportMetadata } from '@/components/reports/ListReportMetadata'
import { PopoverReportType } from '@/components/reports/PopoverReportType'
import { PopoverReportVotes } from '@/components/reports/PopoverReportVotes'
import { PopoverTimeline } from '@/components/reports/PopoverTimeline'
import { PopoverTimelineDebate } from '@/components/reports/PopoverTimelineDebate'
import { TextAskedBy } from '@/components/reports/TextAskedBy'
import { TextReportLinkLines } from '@/components/reports/TextReportLinkLines'
import { BUDGET_HEAD_LINK_LABEL } from '@/constants/budgets/constants'
import {
  PAGE_TITLE_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  REPORT_HEADER_ACTION_CLASS_NAME,
  REPORT_HEADER_CLASS_NAME,
  REPORT_HEADER_MAIN_CLASS_NAME,
} from '@/constants/reports/constants'
import { useWhoSpoke } from '@/hooks/useWhoSpoke'
import { countReportHeaderLinkClick } from '@/lib/analytics'
import { isTimelineShown } from '@/lib/billTimeline'
import {
  formatBudgetTitle,
  getReportBudgetHeadParams,
  getReportBudgetYear,
} from '@/lib/budget'
import { buildReportCitation } from '@/lib/citation'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import { getSittingYear } from '@/lib/sittingYears'
import { cn } from '@/lib/utils'
import { getWhoSpokeEntries, isWhoSpokeShown } from '@/lib/whoSpoke'
import { Link } from '@tanstack/react-router'

interface SectionReportHeaderProps {
  report: GetReportResponse
  officialRecordUrl: string | null
  headerLinks: ReportLinkData[]
}

export function SectionReportHeader({
  report,
  officialRecordUrl,
  headerLinks,
}: SectionReportHeaderProps) {
  const timelineBill =
    report.bill !== null && isTimelineShown(report.bill) ? report.bill : null
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without debate_reports
  const debateReports = report.debate_reports ?? null
  const isTimelineAvailable = timelineBill !== null || debateReports !== null
  const whoSpokeEntries = getWhoSpokeEntries(report.speeches)
  const hasWhoSpoke = isWhoSpokeShown(report, whoSpokeEntries)
  const { isHidden: isWhoSpokeHidden } = useWhoSpoke()
  const parliaments = useGetAllParliaments()
  const legislativeAssemblyElectionYear =
    findLegislativeAssemblyByDate(
      parliaments.data?.legislative_assemblies ?? [],
      report.sitting_date
    )?.election_year ?? null
  const budgetYear = getReportBudgetYear(report)
  const budgetHeadParams = getReportBudgetHeadParams(report)
  return (
    <div
      onClick={countReportHeaderLinkClick}
      className={cn(
        REPORT_HEADER_CLASS_NAME,
        // The open Who spoke column fills the right side, so the rule runs over it too
        hasWhoSpoke && !isWhoSpokeHidden && 'xl:after:max-w-none'
      )}
    >
      <BreadcrumbReport
        sittingDate={report.sitting_date}
        sittingsTarget={{
          parliamentNumber: report.parliament_number,
          legislativeAssemblyElectionYear,
          year: getSittingYear(report.sitting_date),
        }}
      />
      <div className={REPORT_HEADER_MAIN_CLASS_NAME}>
        <div className="mb-0.5 flex flex-wrap gap-2">
          <PopoverReportType reportType={report.report_type} />
          <PopoverReportVotes report={report} />
        </div>
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <h1 tabIndex={-1} className={PAGE_TITLE_CLASS_NAME}>
            {report.title}
          </h1>
          <div className="print:hidden">
            <ButtonCopyLink
              path={`/reports/${encodeURIComponent(report.report_slug)}`}
            />
          </div>
        </div>
        {report.subtitle && (
          <p className="text-muted-foreground max-w-prose text-base">
            {report.subtitle}
          </p>
        )}
        <TextAskedBy
          askers={report.askers}
          continuedReports={report.continued_reports}
        />
        <TextReportLinkLines links={headerLinks} />
        <div className="print-source text-muted-foreground mt-2 flex flex-wrap gap-x-5 text-sm">
          <ListReportMetadata report={report} />
          {officialRecordUrl !== null && (
            <LinkExternal href={officialRecordUrl}>Source</LinkExternal>
          )}
          {budgetYear !== undefined && (
            <Link
              to="/budgets/$year"
              params={{ year: budgetYear }}
              className={cn(UNDERLINED_LINK_CLASS_NAME, 'print:hidden')}
            >
              {formatBudgetTitle(budgetYear)}
            </Link>
          )}
          {budgetHeadParams !== undefined && (
            <Link
              to="/budgets/$year/head-{$code}"
              params={budgetHeadParams}
              className={cn(UNDERLINED_LINK_CLASS_NAME, 'print:hidden')}
            >
              {BUDGET_HEAD_LINK_LABEL}
            </Link>
          )}
        </div>
        {(isTimelineAvailable || hasWhoSpoke) && (
          <div className="mt-3 flex gap-2 sm:hidden">
            {timelineBill !== null && (
              <PopoverTimeline
                key={report.report_slug}
                bill={timelineBill}
                reportSlug={report.report_slug}
                align="start"
              />
            )}
            {debateReports !== null && (
              <PopoverTimelineDebate
                key={report.report_slug}
                debateReports={debateReports}
                reportSlug={report.report_slug}
                align="start"
              />
            )}
            {hasWhoSpoke && (
              <ButtonWhoSpoke
                entries={whoSpokeEntries}
                reportSlug={report.report_slug}
                align="start"
              />
            )}
          </div>
        )}
      </div>
      <div
        data-report-actions
        className={cn(
          REPORT_HEADER_ACTION_CLASS_NAME,
          'flex gap-2 print:hidden'
        )}
      >
        {timelineBill !== null && (
          <div className="max-sm:hidden">
            <PopoverTimeline
              key={report.report_slug}
              bill={timelineBill}
              reportSlug={report.report_slug}
              align="end"
            />
          </div>
        )}
        {debateReports !== null && (
          <div className="max-sm:hidden">
            <PopoverTimelineDebate
              key={report.report_slug}
              debateReports={debateReports}
              reportSlug={report.report_slug}
              align="end"
            />
          </div>
        )}
        {hasWhoSpoke && (
          <div className="empty:hidden max-sm:hidden">
            <ButtonWhoSpoke
              entries={whoSpokeEntries}
              reportSlug={report.report_slug}
              align="end"
            />
          </div>
        )}
        <ButtonCopyCitation
          citation={buildReportCitation(
            report.sitting_date,
            report.volume_number,
            report.parliament_number,
            report.column_start,
            report.column_end
          )}
          reportTitle={report.title}
          reportSubtitle={report.subtitle}
          reportSlug={report.report_slug}
          officialRecordUrl={report.official_record_url}
        />
      </div>
    </div>
  )
}
