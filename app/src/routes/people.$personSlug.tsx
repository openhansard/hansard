import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetPerson } from '@/api/people/getPerson'
import { useGetPersonPrintedRanges } from '@/api/people/getPersonPrintedRanges'
import type { GetPersonReportsResponse } from '@/api/people/getPersonReports'
import { useGetPersonReports } from '@/api/people/getPersonReports'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeErrorLoadMore } from '@/components/layout/NoticeErrorLoadMore'
import { PageHeader } from '@/components/layout/PageHeader'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { TextMutedCount } from '@/components/layout/TextMutedCount'
import { BadgeSittingMember } from '@/components/people/BadgeSittingMember'
import { ListPersonBillsByParliament } from '@/components/people/ListPersonBillsByParliament'
import { ListPersonReports } from '@/components/people/ListPersonReports'
import { NoticeErrorPerson } from '@/components/people/NoticeErrorPerson'
import { NoticeErrorPersonBills } from '@/components/people/NoticeErrorPersonBills'
import { NoticeErrorPersonReports } from '@/components/people/NoticeErrorPersonReports'
import { NoticeNotFoundPerson } from '@/components/people/NoticeNotFoundPerson'
import { SectionPersonRecord } from '@/components/people/SectionPersonRecord'
import { SkeletonPerson } from '@/components/people/SkeletonPerson'
import { TextHandAliasNoteMarker } from '@/components/people/TextHandAliasNoteMarker'
import { TextPersonSummary } from '@/components/people/TextPersonSummary'
import { TextSpellingNoteMarker } from '@/components/people/TextSpellingNoteMarker'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Button } from '@/components/ui/button'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  FILTER_ALL,
  LOWEST_PERSON_ID,
  NUMBER_LOCALE,
} from '@/constants/constants'
import {
  PERSON_ID_TO_HAND_ALIAS_NOTE,
  PERSON_TITLE_SUFFIX,
  SPELLING_NOTE_NUMBER,
} from '@/constants/people/constants'
import { PersonBillsFilter, PersonReportFilter } from '@/constants/people/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useAllPersonBills } from '@/hooks/useAllPersonBills'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  countPersonBills,
  groupPersonBillsByParliament,
} from '@/lib/personBills'
import { formatOtherNames, getNameSpellings } from '@/lib/personName'
import { formatLatestPrintedOffice } from '@/lib/personSummary'
import {
  buildPersonSlug,
  getMembershipToPartyNote,
  isNotFoundError,
  isSittingMember,
  parsePersonSlug,
} from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import { useEffect } from 'react'
import { z } from 'zod'

const personSearchSchema = z.object({
  filter: z
    .union([z.enum(PersonReportFilter), z.enum(PersonBillsFilter)])
    .optional()
    .catch(undefined),
  type: z.enum(ReportType).optional().catch(undefined),
})

export const Route = createFileRoute('/people/$personSlug')({
  validateSearch: personSearchSchema,
  component: function PagePerson() {
    const { personSlug } = Route.useParams()
    const { filter, type } = Route.useSearch()
    const navigate = useNavigate()
    const { personId, slug } = parsePersonSlug(personSlug)
    const person = useGetPerson({ person_id: personId })
    const printedRanges = useGetPersonPrintedRanges({ person_id: personId })
    const parliaments = useGetAllParliaments()
    const reportFilter = filter === PersonBillsFilter.BILLS ? undefined : filter
    const reportType = filter === undefined ? type : undefined
    const reports = useGetPersonReports({
      person_id: personId,
      filter: reportFilter,
      type: reportType,
    })
    const { bills } = useAllPersonBills(personId)
    const billGroups =
      bills.data && !bills.hasNextPage
        ? groupPersonBillsByParliament(
            bills.data.pages.flatMap((page) => page.bills)
          )
        : undefined
    const canonicalSlug = person.data?.person_slug
    useDocumentTitle(
      person.data && `${person.data.canonical_name}, ${PERSON_TITLE_SUFFIX}`
    )

    useEffect(
      function redirectToCanonicalSlug() {
        if (canonicalSlug === undefined || canonicalSlug === slug) return
        void navigate({
          to: '/people/$personSlug',
          params: { personSlug: `${personId}-${canonicalSlug}` },
          search: true,
          replace: true,
        })
      },
      [canonicalSlug, slug, personId, navigate]
    )

    function retryPerson() {
      void person.refetch()
    }

    function retryReports() {
      void reports.refetch()
    }

    function loadMoreReports() {
      void reports.fetchNextPage()
    }

    function retryBills() {
      if (bills.isLoadingError) void bills.refetch()
      else void bills.fetchNextPage()
    }

    function changeTab(nextTab: string) {
      void navigate({
        to: '/people/$personSlug',
        params: { personSlug },
        search: (previous) => ({
          ...previous,
          filter: getFilterOfTab(nextTab),
          type: undefined,
        }),
        resetScroll: false,
      })
    }

    function changeType(nextType: string) {
      void navigate({
        to: '/people/$personSlug',
        params: { personSlug },
        search: (previous) => ({
          ...previous,
          type: nextType === FILTER_ALL ? undefined : (nextType as ReportType),
        }),
        resetScroll: false,
      })
    }

    function getFilterOfTab(nextTab: string) {
      if (nextTab === PersonReportFilter.ASKED) return PersonReportFilter.ASKED
      if (nextTab === PersonBillsFilter.BILLS) return PersonBillsFilter.BILLS
      return undefined
    }

    function getReportCount(firstPage: GetPersonReportsResponse) {
      if (reportFilter === PersonReportFilter.ASKED) {
        return firstPage.questions_asked_count
      }
      if (reportType === undefined) return firstPage.total_count
      const typeCount = firstPage.type_counts.find(
        (entry) => entry.report_type === reportType
      )
      return typeCount?.count ?? 0
    }

    function renderReports(personName: string) {
      if (reports.isLoading || reports.isPlaceholderData) {
        return <SkeletonReportRows />
      }
      if (reports.isLoadingError || !reports.data) {
        return (
          <NoticeErrorPersonReports
            onRetry={retryReports}
            isRetrying={reports.isRefetching}
          />
        )
      }
      const [firstPage] = reports.data.pages
      const personReports = reports.data.pages.flatMap((page) => page.reports)
      const reportCount = getReportCount(firstPage)
      return (
        <div className="space-y-4">
          {reports.hasNextPage && !reports.isFetchNextPageError && (
            <p role="status" className="text-muted-foreground text-sm">
              Showing {personReports.length.toLocaleString(NUMBER_LOCALE)} of{' '}
              {reportCount.toLocaleString(NUMBER_LOCALE)}. More load as you
              scroll.
            </p>
          )}
          <ListPersonReports
            reports={personReports}
            filter={reportFilter}
            reportType={reportType}
            personName={personName}
          />
          <PaginationInfiniteScroll
            hasNextPage={reports.hasNextPage}
            isFetchingNextPage={reports.isFetchingNextPage}
            isFetchNextPageError={reports.isFetchNextPageError}
            onLoadMore={loadMoreReports}
            loadingRows={<SkeletonReportRows />}
            shownCount={personReports.length}
          />
        </div>
      )
    }

    function renderBills(personName: string) {
      if (bills.isLoadingError) {
        return (
          <NoticeErrorPersonBills
            onRetry={retryBills}
            isRetrying={bills.isRefetching}
          />
        )
      }
      if (bills.isFetchNextPageError && bills.data) {
        return (
          <div className="space-y-4">
            <ListPersonBillsByParliament
              groups={groupPersonBillsByParliament(
                bills.data.pages.flatMap((page) => page.bills)
              )}
              personName={personName}
            />
            <NoticeErrorLoadMore
              onRetry={retryBills}
              isRetrying={bills.isFetchingNextPage}
            />
          </div>
        )
      }
      if (billGroups === undefined) return <SkeletonReportRows />
      return (
        <ListPersonBillsByParliament
          groups={billGroups}
          personName={personName}
        />
      )
    }

    if (!(personId >= LOWEST_PERSON_ID)) return <NoticeNotFoundPerson />
    if (person.isLoading) return <SkeletonPerson />
    if (person.isLoadingError && isNotFoundError(person.error)) {
      return <NoticeNotFoundPerson />
    }
    if (person.isLoadingError || !person.data) {
      return (
        <NoticeErrorPerson
          onRetry={retryPerson}
          isRetrying={person.isRefetching}
        />
      )
    }

    const { data } = person
    const nameVariants = data.name_variants.join('; ')
    const nameSpellings = getNameSpellings(data)
    const otherNames = formatOtherNames(nameSpellings)
    const firstPartyNoteNumber =
      nameSpellings.length > 0 ? SPELLING_NOTE_NUMBER + 1 : 1
    const membershipToPartyNote = getMembershipToPartyNote(
      data.memberships,
      firstPartyNoteNumber
    )
    const handAliasNote = PERSON_ID_TO_HAND_ALIAS_NOTE[data.person_id]
    const firstReportsPage = reports.data?.pages[0]
    const hasSearchLink = firstReportsPage?.total_count !== 0
    const latestOffice = formatLatestPrintedOffice(
      data.memberships,
      printedRanges.data?.memberships ?? [],
      parliaments.data?.parliaments ?? []
    )

    return (
      <div className="space-y-8">
        <PageHeader
          title={
            <>
              {data.canonical_name}
              {handAliasNote !== undefined && (
                <TextHandAliasNoteMarker
                  number={firstPartyNoteNumber + membershipToPartyNote.size}
                />
              )}
            </>
          }
          badge={isSittingMember(data.memberships) && <BadgeSittingMember />}
          description={
            <TextPersonSummary
              memberships={data.memberships}
              membershipToPartyNote={membershipToPartyNote}
              latestOffice={latestOffice}
            />
          }
          belowDescription={
            nameVariants === '' && otherNames === '' ? undefined : (
              <p className="text-muted-foreground max-w-prose text-base">
                {otherNames !== '' && (
                  <>
                    {otherNames}
                    <TextSpellingNoteMarker />
                  </>
                )}
                {nameVariants !== '' && otherNames !== '' && <br />}
                {nameVariants !== '' && `Also recorded as: ${nameVariants}`}
              </p>
            )
          }
          titleAction={
            <ButtonCopyLink
              path={`/people/${buildPersonSlug(data.person_id, data.person_slug)}`}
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
                    <Link to="/people">
                      <ChevronLeft
                        aria-hidden="true"
                        className="size-4 sm:hidden"
                      />
                      People
                    </Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="max-sm:hidden" />
                <BreadcrumbItem className="max-sm:hidden">
                  <BreadcrumbPage>{data.canonical_name}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        <SectionPersonRecord
          personId={data.person_id}
          personName={data.canonical_name}
          memberships={data.memberships}
          parliamentCounts={data.parliament_counts}
          nameSpellings={nameSpellings}
          membershipToPartyNote={membershipToPartyNote}
          handAliasNote={handAliasNote}
        />
        <TextReportProblem title={data.canonical_name} />
        <section aria-labelledby="reports" className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <HeadingSection
              id="reports"
              name="Reports"
              headingClassName="font-serif text-xl lg:text-2xl"
            />
            {hasSearchLink && (
              <Button asChild variant="link" size="sm">
                <Link to="/search" search={{ person: data.person_id }}>
                  Search this person's speeches
                </Link>
              </Button>
            )}
          </div>
          <Tabs
            value={filter ?? FILTER_ALL}
            onValueChange={changeTab}
            className="gap-4"
          >
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <TabsList
                variant="line"
                className="flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
              >
                <TabsTrigger value={FILTER_ALL}>
                  All reports
                  <TextMutedCount
                    count={firstReportsPage?.total_count}
                    isLoading={reports.isLoading}
                  />
                </TabsTrigger>
                <TabsTrigger value={PersonReportFilter.ASKED}>
                  Questions asked
                  <TextMutedCount
                    count={firstReportsPage?.questions_asked_count}
                    isLoading={reports.isLoading}
                  />
                </TabsTrigger>
                <TabsTrigger value={PersonBillsFilter.BILLS}>
                  Bills spoken on
                  <TextMutedCount
                    count={billGroups && countPersonBills(billGroups)}
                    isLoading={
                      billGroups === undefined &&
                      !bills.isLoadingError &&
                      !bills.isFetchNextPageError
                    }
                  />
                </TabsTrigger>
              </TabsList>
              {filter === undefined && (
                <Select value={type ?? FILTER_ALL} onValueChange={changeType}>
                  <SelectTrigger aria-label="Type" className="w-full sm:w-56">
                    <SelectValue>
                      {type === undefined
                        ? 'All types'
                        : REPORT_TYPE_LABELS[type]}
                    </SelectValue>
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value={FILTER_ALL}>All types</SelectItem>
                    {(firstReportsPage?.type_counts ?? []).map((typeCount) => (
                      <SelectItem
                        key={typeCount.report_type}
                        value={typeCount.report_type}
                        className="*:[span]:last:w-full"
                      >
                        <span className="flex w-full justify-between gap-4">
                          {REPORT_TYPE_LABELS[typeCount.report_type]}
                          <TextMutedCount count={typeCount.count} />
                        </span>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              )}
            </div>
            <TabsContent value={FILTER_ALL}>
              {renderReports(data.canonical_name)}
            </TabsContent>
            <TabsContent value={PersonReportFilter.ASKED}>
              {renderReports(data.canonical_name)}
            </TabsContent>
            <TabsContent value={PersonBillsFilter.BILLS}>
              {renderBills(data.canonical_name)}
            </TabsContent>
          </Tabs>
        </section>
      </div>
    )
  },
})
