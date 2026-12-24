import type { GetActResponse } from '@/api/acts/getAct'
import { useGetAct } from '@/api/acts/getAct'
import { BreadcrumbAct } from '@/components/acts/BreadcrumbAct'
import { FormFilterActEvents } from '@/components/acts/FormFilterActEvents'
import { ListActEvents } from '@/components/acts/ListActEvents'
import { NoticeEmptyActEvents } from '@/components/acts/NoticeEmptyActEvents'
import { NoticeErrorAct } from '@/components/acts/NoticeErrorAct'
import { NoticeNotFoundAct } from '@/components/acts/NoticeNotFoundAct'
import { RowActRepeal } from '@/components/acts/RowActEvent'
import { SkeletonAct } from '@/components/acts/SkeletonAct'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent } from '@/components/ui/tabs'
import {
  ACT_TITLE_SUFFIX,
  ALL_EVENTS_TAB,
  SEARCH_ACT_REPORTS_LABEL,
} from '@/constants/acts/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  countActEventsByKind,
  findOriginalEntryOrdinal,
  getActEventsNewestFirst,
  getActGroupsNewestFirst,
  getAvailableActEventKinds,
  parseActEventTab,
} from '@/lib/actTimeline'
import { formatBudgetTitle, getSupplyActBudgetYear } from '@/lib/budget'
import { cn, isActNotFoundError } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { z } from 'zod'

const actSearchSchema = z.object({
  kind: z.string().optional().catch(undefined),
})

function hasActReports(act: GetActResponse): boolean {
  return [
    act.bill,
    ...act.entries.map((entry) => entry.bill),
    ...act.bills,
  ].some((bill) => bill !== null && bill.reports.length > 0)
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

    if (act.isLoading) return <SkeletonAct ssoCode={ssoCode} />
    if (act.isLoadingError && isActNotFoundError(act.error)) {
      return <NoticeNotFoundAct />
    }
    if (act.isLoadingError || !act.data) {
      return <NoticeErrorAct onRetry={retryAct} isRetrying={act.isRefetching} />
    }

    const { data } = act
    const budgetYear = getSupplyActBudgetYear(data.sso_code)
    const billsWithoutEntry = data.bill === null ? data.bills : [data.bill]
    const events = getActEventsNewestFirst(data.entries, billsWithoutEntry)
    const eventCounts = countActEventsByKind(events)
    const availableKinds = getAvailableActEventKinds(eventCounts)
    const tab = parseActEventTab(kind, availableKinds)
    const hasFilter = availableKinds.length > 1
    const hasSearchLink = hasActReports(data)
    const repealRow = data.repeal_date !== null &&
      data.repeal_status !== null && (
        <RowActRepeal
          repealDate={data.repeal_date}
          repealStatus={data.repeal_status}
        />
      )

    function changeTab(nextTab: string) {
      void navigate({
        to: '/acts/$ssoCode',
        params: { ssoCode },
        search: { kind: nextTab === ALL_EVENTS_TAB ? undefined : nextTab },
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
            <p className="print-source text-muted-foreground flex flex-wrap gap-x-5 gap-y-1 text-sm">
              <LinkExternal href={data.sso_url}>Source</LinkExternal>
              {budgetYear !== undefined && (
                <Link
                  to="/budgets/$year"
                  params={{ year: budgetYear }}
                  className={cn(UNDERLINED_LINK_CLASS_NAME, 'print:hidden')}
                >
                  {formatBudgetTitle(budgetYear)}
                </Link>
              )}
              {hasSearchLink && (
                <Link
                  to="/search"
                  search={{ act: data.sso_code }}
                  className={cn(
                    UNDERLINED_LINK_CLASS_NAME,
                    'sm:hidden print:hidden'
                  )}
                >
                  {SEARCH_ACT_REPORTS_LABEL}
                </Link>
              )}
            </p>
          }
          breadcrumb={<BreadcrumbAct name={data.title} />}
        />
        <Tabs value={tab} onValueChange={changeTab} className="gap-4">
          {(hasFilter || hasSearchLink) && (
            <div
              className={cn(
                'flex flex-wrap items-center justify-end gap-x-4 gap-y-2',
                !hasFilter && 'max-sm:hidden'
              )}
            >
              {hasFilter && (
                <FormFilterActEvents
                  availableKinds={availableKinds}
                  counts={eventCounts}
                />
              )}
              {hasSearchLink && (
                <Button
                  asChild
                  variant="link"
                  size="sm"
                  className="max-sm:hidden"
                >
                  <Link to="/search" search={{ act: data.sso_code }}>
                    {SEARCH_ACT_REPORTS_LABEL}
                  </Link>
                </Button>
              )}
            </div>
          )}
          {events.length === 0 ? (
            <NoticeEmptyActEvents />
          ) : (
            <TabsContent value={tab}>
              <ListActEvents
                events={events}
                groups={getActGroupsNewestFirst(
                  data.entries,
                  billsWithoutEntry
                )}
                tab={tab}
                actTitle={data.title}
                originalOrdinal={findOriginalEntryOrdinal(
                  data.title,
                  data.entries
                )}
                repealRow={repealRow}
              />
            </TabsContent>
          )}
        </Tabs>
        <div className="border-separator border-t pt-4">
          <TextReportProblem title={data.title} />
        </div>
      </div>
    )
  },
})
