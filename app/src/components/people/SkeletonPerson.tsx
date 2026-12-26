import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { TextMutedCount } from '@/components/layout/TextMutedCount'
import { BreadcrumbPerson } from '@/components/people/BreadcrumbPerson'
import { ChartPersonRecord } from '@/components/people/ChartPersonRecord'
import { SkeletonPersonBills } from '@/components/people/SkeletonPersonBills'
import { SkeletonPersonDivisions } from '@/components/people/SkeletonPersonDivisions'
import { SkeletonPersonPutForward } from '@/components/people/SkeletonPersonPutForward'
import { SkeletonReportsBySitting } from '@/components/reports/SkeletonReportsBySitting'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  CONTACT_EMAIL,
  FILTER_ALL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { RECORDED_VOTES_LABEL } from '@/constants/divisions/constants'
import {
  SEARCH_QUESTIONS_LINK_LABEL,
  SEARCH_SPEECHES_LINK_LABEL,
} from '@/constants/people/constants'
import type {
  PersonBillsFilter,
  PersonDivisionsFilter,
  PersonPutForwardFilter,
  PersonReportFilter,
} from '@/constants/people/enums'
import {
  PersonBillsFilter as BillsFilter,
  PersonDivisionsFilter as DivisionsFilter,
  PersonPutForwardFilter as PutForwardFilter,
  PersonReportFilter as ReportFilter,
} from '@/constants/people/enums'
import { PUT_FORWARD_TAB_LABEL } from '@/constants/putForward/constants'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { Link } from '@tanstack/react-router'

const PERSON_SUMMARY_LINE_COUNT = 2

interface SkeletonPersonProps {
  personId: number
  filter:
    | PersonReportFilter
    | PersonPutForwardFilter
    | PersonBillsFilter
    | PersonDivisionsFilter
    | undefined
  type: ReportType | undefined
  onChangeTab: (nextTab: string) => void
  onChangeType: (nextType: string) => void
}

export function SkeletonPerson({
  personId,
  filter,
  type,
  onChangeTab,
  onChangeType,
}: SkeletonPersonProps) {
  const isAskedTab = filter === ReportFilter.ASKED
  const typeLabel = type === undefined ? 'All types' : REPORT_TYPE_LABELS[type]
  return (
    <div className="space-y-8">
      <SkeletonPageHeader
        descriptionLineCount={PERSON_SUMMARY_LINE_COUNT}
        descriptionClassName="max-w-md"
        breadcrumb={
          <BreadcrumbPerson name={<Skeleton className="h-4 w-40" />} />
        }
      />
      <div className="space-y-4">
        <ChartPersonRecord personId={personId} />
      </div>
      {CONTACT_EMAIL && (
        <p className="text-sm print:hidden">
          <span className={UNDERLINED_LINK_CLASS_NAME}>Report an error</span>
        </p>
      )}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <h2 className="min-w-0 font-serif text-xl lg:text-2xl">Reports</h2>
          </div>
          <Button asChild variant="link" size="sm">
            <Link
              to="/search"
              search={
                isAskedTab
                  ? { person: personId, asked: true }
                  : { person: personId }
              }
            >
              {isAskedTab
                ? SEARCH_QUESTIONS_LINK_LABEL
                : SEARCH_SPEECHES_LINK_LABEL}
            </Link>
          </Button>
        </div>
        <Tabs
          value={filter ?? FILTER_ALL}
          onValueChange={onChangeTab}
          className="gap-4"
        >
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <TabsList
              variant="line"
              className="flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
            >
              <TabsTrigger value={FILTER_ALL}>
                <span className="sm:hidden">All</span>
                <span className="max-sm:hidden">All reports</span>
                <TextMutedCount count={undefined} isLoading />
              </TabsTrigger>
              <TabsTrigger value={ReportFilter.ASKED}>
                <span className="sm:hidden">Questions</span>
                <span className="max-sm:hidden">Questions asked</span>
                <TextMutedCount count={undefined} isLoading />
              </TabsTrigger>
              <TabsTrigger value={PutForwardFilter.PUT_FORWARD}>
                {PUT_FORWARD_TAB_LABEL}
                <TextMutedCount count={undefined} isLoading />
              </TabsTrigger>
              <TabsTrigger value={BillsFilter.BILLS}>
                <span className="sm:hidden">Bills</span>
                <span className="max-sm:hidden">Bills spoken on</span>
                <TextMutedCount count={undefined} isLoading />
              </TabsTrigger>
              <TabsTrigger value={DivisionsFilter.VOTES}>
                <span className="sm:hidden">Votes</span>
                <span className="max-sm:hidden">{RECORDED_VOTES_LABEL}</span>
                <TextMutedCount count={undefined} isLoading />
              </TabsTrigger>
            </TabsList>
            {filter === undefined && (
              <Select value={type ?? FILTER_ALL} onValueChange={onChangeType}>
                <SelectTrigger aria-label="Type" className="w-full sm:w-56">
                  <SelectValue>{typeLabel}</SelectValue>
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={FILTER_ALL}>All types</SelectItem>
                  {type !== undefined && (
                    <SelectItem value={type}>{typeLabel}</SelectItem>
                  )}
                </SelectContent>
              </Select>
            )}
          </div>
          <TabsContent value={filter ?? FILTER_ALL}>
            {filter === BillsFilter.BILLS && <SkeletonPersonBills />}
            {filter === PutForwardFilter.PUT_FORWARD && (
              <SkeletonPersonPutForward />
            )}
            {filter === DivisionsFilter.VOTES && <SkeletonPersonDivisions />}
            {(filter === undefined || filter === ReportFilter.ASKED) && (
              <SkeletonReportsBySitting />
            )}
          </TabsContent>
        </Tabs>
      </section>
    </div>
  )
}
