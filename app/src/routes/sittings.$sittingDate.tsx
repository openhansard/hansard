import { useGetAllMinutes } from '@/api/minutes/getAllMinutes'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetRefresh } from '@/api/refresh/getRefresh'
import { useGetSitting } from '@/api/sittings/getSitting'
import { useGetSittingAttachedFiles } from '@/api/sittings/getSittingAttachedFiles'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { ListAttachedFiles } from '@/components/layout/ListAttachedFiles'
import { PageHeader } from '@/components/layout/PageHeader'
import { SkeletonSource } from '@/components/layout/SkeletonSource'
import { TextSource } from '@/components/layout/TextSource'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { BreadcrumbSitting } from '@/components/sittings/BreadcrumbSitting'
import { ChartAttendance } from '@/components/sittings/ChartAttendance'
import { ListSittingNeighbours } from '@/components/sittings/ListSittingNeighbours'
import { ListSittingReports } from '@/components/sittings/ListSittingReports'
import { NoticeAttendanceUnavailable } from '@/components/sittings/NoticeAttendanceUnavailable'
import { NoticeErrorSitting } from '@/components/sittings/NoticeErrorSitting'
import { NoticeNotFoundSitting } from '@/components/sittings/NoticeNotFoundSitting'
import { SkeletonSitting } from '@/components/sittings/SkeletonSitting'
import { Button } from '@/components/ui/button'
import {
  ATTACHED_FILES_HEADING,
  ATTACHED_FILES_HEADING_ID,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  MINUTES_FIRST_SITTING,
  SITTING_SEARCH_LINK_TEXT,
  START_TIME_FIRST_SITTING,
} from '@/constants/sittings/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  buildSittingAttachedFileNotes,
  canListAttachedFiles,
} from '@/lib/attachedFiles'
import {
  formatParliament,
  formatSittingDate,
  formatStartTime,
} from '@/lib/format'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import { buildLegislatureKey } from '@/lib/legislatureSeating'
import { buildSittingRecordUrl } from '@/lib/officialRecord'
import { getSittingYear } from '@/lib/sittingYears'
import { cn, formatCount, isNotFoundError } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'

export const Route = createFileRoute('/sittings/$sittingDate')({
  component: function PageSitting() {
    const { sittingDate } = Route.useParams()
    const { data, isLoading, isLoadingError, error, refetch, isRefetching } =
      useGetSitting({ sitting_date: sittingDate })
    const { data: attachedFilesResponse, isLoading: isLoadingAttachedFiles } =
      useGetSittingAttachedFiles(
        canListAttachedFiles(sittingDate)
          ? { sitting_date: sittingDate }
          : undefined
      )
    const canListMinutes = sittingDate >= MINUTES_FIRST_SITTING
    const { data: minutesResponse } = useGetAllMinutes(
      canListMinutes
        ? { date_from: sittingDate, date_to: sittingDate }
        : undefined
    )
    const refresh = useGetRefresh()
    const parliaments = useGetAllParliaments()
    useDocumentTitle(
      data && `Sitting of ${formatSittingDate(data.sitting_date)}`
    )

    function retrySitting() {
      void refetch()
    }

    if (isLoading) {
      return (
        <SkeletonSitting
          hasStartTime={sittingDate >= START_TIME_FIRST_SITTING}
          canListMinutes={canListMinutes}
        />
      )
    }
    if (isLoadingError && isNotFoundError(error)) {
      return (
        <NoticeNotFoundSitting
          sittingDate={sittingDate}
          latestSittingDate={refresh.data?.latest_sitting_date ?? null}
          isLatestSittingDateLoading={refresh.isLoading}
        />
      )
    }
    if (isLoadingError || !data) {
      return (
        <NoticeErrorSitting onRetry={retrySitting} isRetrying={isRefetching} />
      )
    }

    const formattedDate = formatSittingDate(data.sitting_date)
    const reportCount = data.reports.length
    const legislativeAssemblyElectionYear =
      findLegislativeAssemblyByDate(
        parliaments.data?.legislative_assemblies ?? [],
        data.sitting_date
      )?.election_year ?? null
    const parliamentLabel = formatParliament(data.parliament_number)
    // An Assembly sitting links its term's Seats page once the terms have loaded, and until then its label is plain text
    const isLegislatureKnown =
      data.parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
      legislativeAssemblyElectionYear !== null
    const detailsAfterParliament = [
      `volume ${data.volume_number}`,
      data.sitting_number !== null ? `sitting ${data.sitting_number}` : '',
      data.session_number !== null ? `session ${data.session_number}` : '',
    ]
      .filter((part) => part !== '')
      .join(', ')
    const minutesFileUrl = minutesResponse?.minutes[0]?.file_url
    const attachedFileNotes = buildSittingAttachedFileNotes(
      attachedFilesResponse?.files ?? [],
      data.reports.map((report) => report.report_slug)
    )

    return (
      <div className="max-w-[70ch] space-y-8">
        <PageHeader
          title={`Sitting of ${formattedDate}`}
          description={
            <span className="print-source flex flex-wrap gap-x-5">
              {data.start_time !== null && (
                <span className="basis-full">
                  Began at {formatStartTime(data.start_time)}
                </span>
              )}
              {/* The links get their own line, so the second one arrives without moving the first */}
              <span className={cn(canListMinutes && 'basis-full')}>
                {formatCount(reportCount, 'report', 'reports')},{' '}
                {isLegislatureKnown ? (
                  <Link
                    to="/seats/{-$legislatureKey}"
                    params={{
                      legislatureKey: buildLegislatureKey(
                        data.parliament_number,
                        legislativeAssemblyElectionYear
                      ),
                    }}
                    className={UNDERLINED_LINK_CLASS_NAME}
                  >
                    {parliamentLabel}
                  </Link>
                ) : (
                  parliamentLabel
                )}
                , {detailsAfterParliament}
              </span>
              <LinkExternal href={buildSittingRecordUrl(data.sitting_date)}>
                source
              </LinkExternal>
              {minutesFileUrl && (
                <LinkExternal href={minutesFileUrl}>
                  Minutes (Votes and Proceedings)
                </LinkExternal>
              )}
            </span>
          }
          titleAction={
            <ButtonCopyLink
              path={`/sittings/${encodeURIComponent(data.sitting_date)}`}
            />
          }
          breadcrumb={
            <BreadcrumbSitting
              target={{
                parliamentNumber: data.parliament_number,
                legislativeAssemblyElectionYear,
                year: getSittingYear(data.sitting_date),
              }}
              name={formattedDate}
            />
          }
        />
        <section aria-labelledby="attendance" className="space-y-4">
          <HeadingSection
            id="attendance"
            name="Attendance"
            headingClassName="font-serif text-xl lg:text-2xl"
          />
          {data.is_attendance_available ? (
            <ChartAttendance
              attendance={data.attendance}
              sittingDate={data.sitting_date}
              parliamentNumber={data.parliament_number}
            />
          ) : (
            <NoticeAttendanceUnavailable />
          )}
        </section>
        <section aria-labelledby="reports" className="space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <HeadingSection
              id="reports"
              name="Reports"
              headingClassName="font-serif text-xl lg:text-2xl"
            />
            <Button asChild variant="link" size="sm">
              <Link
                to="/search"
                search={{ from: data.sitting_date, to: data.sitting_date }}
              >
                {SITTING_SEARCH_LINK_TEXT}
              </Link>
            </Button>
          </div>
          <ListSittingReports
            reports={data.reports}
            sittingDate={data.sitting_date}
            noteMarkersByReportSlug={attachedFileNotes.markersByReportSlug}
          />
        </section>
        {attachedFileNotes.notes.length > 0 && (
          <section
            aria-labelledby={ATTACHED_FILES_HEADING_ID}
            className="space-y-2"
          >
            <HeadingSection
              id={ATTACHED_FILES_HEADING_ID}
              name={ATTACHED_FILES_HEADING}
              headingClassName="font-serif text-xl lg:text-2xl"
            />
            <ListAttachedFiles notes={attachedFileNotes.notes} />
          </section>
        )}
        <ListSittingNeighbours
          previousSittingDate={data.previous_sitting_date}
          nextSittingDate={data.next_sitting_date}
        />
        {isLoadingAttachedFiles ? (
          <SkeletonSource sittingDate={data.sitting_date} />
        ) : (
          <div className="border-separator space-y-1 border-t pt-4">
            <TextSource
              sittingDate={data.sitting_date}
              officialRecordUrl={null}
            />
            <TextReportProblem title={`Sitting of ${formattedDate}`} />
          </div>
        )}
      </div>
    )
  },
})
