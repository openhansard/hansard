import type { GetActResponse } from '@/api/acts/getAct'
import { useGetAct } from '@/api/acts/getAct'
import { FormFilterActEvents } from '@/components/acts/FormFilterActEvents'
import { ListActEvents } from '@/components/acts/ListActEvents'
import { NoticeEmptyActEvents } from '@/components/acts/NoticeEmptyActEvents'
import { NoticeErrorAct } from '@/components/acts/NoticeErrorAct'
import { NoticeNotFoundAct } from '@/components/acts/NoticeNotFoundAct'
import { SkeletonAct } from '@/components/acts/SkeletonAct'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { TextSource } from '@/components/layout/TextSource'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Button } from '@/components/ui/button'
import { ACT_SOURCE_NAME, ACT_TITLE_SUFFIX } from '@/constants/acts/constants'
import type { ActEventKind } from '@/constants/acts/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  countActEventsByKind,
  findOriginalEntryOrdinal,
  formatShownActEventKinds,
  getActEventsNewestFirst,
  getAvailableActEventKinds,
  parseShownActEventKinds,
} from '@/lib/actTimeline'
import { isActNotFoundError } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import { z } from 'zod'

const actSearchSchema = z.object({
  kind: z.string().optional().catch(undefined),
})

function hasActReports(act: GetActResponse): boolean {
  return [act.bill, ...act.entries.map((entry) => entry.bill)].some(
    (bill) => bill !== null && bill.reports.length > 0
  )
}

export const Route = createFileRoute('/acts/$ssoCode')({
  validateSearch: actSearchSchema,
  component: function PageAct() {
    const { ssoCode } = Route.useParams()
    const { kind } = Route.useSearch()
    const navigate = useNavigate()
    const act = useGetAct({ sso_code: ssoCode })
    useDocumentTitle(act.data && `${act.data.title}, ${ACT_TITLE_SUFFIX}`)

    function retryAct() {
      void act.refetch()
    }

    if (act.isLoading) return <SkeletonAct />
    if (act.isLoadingError && isActNotFoundError(act.error)) {
      return <NoticeNotFoundAct />
    }
    if (act.isLoadingError || !act.data) {
      return <NoticeErrorAct onRetry={retryAct} isRetrying={act.isRefetching} />
    }

    const { data } = act
    const events = getActEventsNewestFirst(data.entries, data.bill)
    const eventCounts = countActEventsByKind(events)
    const availableKinds = getAvailableActEventKinds(eventCounts)
    const shownKinds = parseShownActEventKinds(kind, availableKinds)
    const hasFilter = availableKinds.length > 1
    const hasSearchLink = hasActReports(data)

    function changeShownKinds(nextShownKinds: ActEventKind[]) {
      void navigate({
        to: '/acts/$ssoCode',
        params: { ssoCode },
        search: {
          kind: formatShownActEventKinds(nextShownKinds, availableKinds),
        },
        replace: true,
        resetScroll: false,
      })
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title={data.title}
          titleAction={
            <ButtonCopyLink
              path={`/acts/${encodeURIComponent(data.sso_code)}`}
            />
          }
          badge={
            data.repeal_status !== null && (
              <Badge variant="tag-quiet">{data.repeal_status}</Badge>
            )
          }
          belowDescription={
            <TextSource
              sourceName={ACT_SOURCE_NAME}
              sittingDate={null}
              officialRecordUrl={data.sso_url}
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
                    <Link to="/acts">
                      <ChevronLeft
                        aria-hidden="true"
                        className="size-4 sm:hidden"
                      />
                      Acts
                    </Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="max-sm:hidden" />
                <BreadcrumbItem className="max-sm:hidden">
                  <BreadcrumbPage>{data.title}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        <div className="space-y-4">
          {(hasFilter || hasSearchLink) && (
            <div className="flex flex-wrap items-center justify-end gap-x-4 gap-y-2">
              {hasFilter && (
                <FormFilterActEvents
                  availableKinds={availableKinds}
                  shownKinds={shownKinds}
                  counts={eventCounts}
                  onShownKindsChange={changeShownKinds}
                />
              )}
              {hasSearchLink && (
                <Button asChild variant="link" size="sm">
                  <Link to="/search" search={{ act: data.sso_code }}>
                    Search the debates on this Act
                  </Link>
                </Button>
              )}
            </div>
          )}
          {events.length === 0 ? (
            <NoticeEmptyActEvents />
          ) : (
            <ListActEvents
              events={events.filter((event) => shownKinds.includes(event.kind))}
              actTitle={data.title}
              originalOrdinal={findOriginalEntryOrdinal(
                data.title,
                data.entries
              )}
            />
          )}
        </div>
        <div className="border-separator border-t pt-4">
          <TextReportProblem title={data.title} />
        </div>
      </div>
    )
  },
})
