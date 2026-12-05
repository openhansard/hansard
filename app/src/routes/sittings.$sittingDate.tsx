import { useGetRefresh } from '@/api/refresh/getRefresh'
import { useGetSitting } from '@/api/sittings/getSitting'
import { useGetSittingAttachedFiles } from '@/api/sittings/getSittingAttachedFiles'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { ListAttachedFiles } from '@/components/layout/ListAttachedFiles'
import { PageHeader } from '@/components/layout/PageHeader'
import { TextSource } from '@/components/layout/TextSource'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { ChartAttendance } from '@/components/sittings/ChartAttendance'
import { ListSittingReports } from '@/components/sittings/ListSittingReports'
import { NoticeAttendanceUnavailable } from '@/components/sittings/NoticeAttendanceUnavailable'
import { NoticeErrorSitting } from '@/components/sittings/NoticeErrorSitting'
import { NoticeNotFoundSitting } from '@/components/sittings/NoticeNotFoundSitting'
import { SkeletonSitting } from '@/components/sittings/SkeletonSitting'
import { SkeletonSittingSource } from '@/components/sittings/SkeletonSittingSource'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import {
  ATTACHED_FILES_HEADING,
  ATTACHED_FILES_HEADING_ID,
} from '@/constants/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  buildSittingAttachedFileNotes,
  canListAttachedFiles,
} from '@/lib/attachedFiles'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { buildSittingRecordUrl } from '@/lib/officialRecord'
import { getSittingYear } from '@/lib/sittingYears'
import { formatCount, isNotFoundError } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'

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
    const refresh = useGetRefresh()
    useDocumentTitle(
      data && `Sitting of ${formatSittingDate(data.sitting_date)}`
    )

    function retrySitting() {
      void refetch()
    }

    if (isLoading) return <SkeletonSitting />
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
    const description = [
      formatCount(reportCount, 'report', 'reports'),
      formatParliament(data.parliament_number),
      `volume ${data.volume_number}`,
      data.sitting_number !== null ? `sitting ${data.sitting_number}` : '',
      data.session_number !== null ? `session ${data.session_number}` : '',
    ]
      .filter((part) => part !== '')
      .join(', ')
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
              {description}
              <LinkExternal href={buildSittingRecordUrl(data.sitting_date)}>
                source
              </LinkExternal>
            </span>
          }
          titleAction={
            <ButtonCopyLink
              path={`/sittings/${encodeURIComponent(data.sitting_date)}`}
            />
          }
          breadcrumb={
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem className="max-sm:hidden">
                  <BreadcrumbLink asChild>
                    <Link to="/">Home</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="max-sm:hidden" />
                <BreadcrumbItem>
                  <BreadcrumbLink
                    asChild
                    className="max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium"
                  >
                    <Link
                      to="/sittings"
                      search={{ parliament: data.parliament_number }}
                      hash={String(getSittingYear(data.sitting_date))}
                    >
                      <ChevronLeft
                        aria-hidden="true"
                        className="size-4 sm:hidden"
                      />
                      Sittings
                    </Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="max-sm:hidden" />
                <BreadcrumbItem className="max-sm:hidden">
                  <BreadcrumbPage>{formattedDate}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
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
          <HeadingSection
            id="reports"
            name="Reports"
            headingClassName="font-serif text-xl lg:text-2xl"
          />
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
        {isLoadingAttachedFiles ? (
          <SkeletonSittingSource />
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
