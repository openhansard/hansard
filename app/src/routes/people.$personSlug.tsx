import {
  getAllParliamentsQueryOptions,
  useGetAllParliaments,
} from '@/api/parliaments/getAllParliaments'
import { getPersonQueryOptions, useGetPerson } from '@/api/people/getPerson'
import {
  getPersonPrintedRangesQueryOptions,
  useGetPersonPrintedRanges,
} from '@/api/people/getPersonPrintedRanges'
import type { GetPersonReportsResponse } from '@/api/people/getPersonReports'
import { useGetPersonReports } from '@/api/people/getPersonReports'
import { ButtonCopyFeedLink } from '@/components/layout/ButtonCopyFeedLink'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeErrorLoadMore } from '@/components/layout/NoticeErrorLoadMore'
import { PageHeader } from '@/components/layout/PageHeader'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { TextMutedCount } from '@/components/layout/TextMutedCount'
import { BreadcrumbPerson } from '@/components/people/BreadcrumbPerson'
import { ListPersonBillsByParliament } from '@/components/people/ListPersonBillsByParliament'
import { ListPersonReports } from '@/components/people/ListPersonReports'
import { NoticeErrorPerson } from '@/components/people/NoticeErrorPerson'
import { NoticeErrorPersonBills } from '@/components/people/NoticeErrorPersonBills'
import { NoticeErrorPersonReports } from '@/components/people/NoticeErrorPersonReports'
import { NoticeNotFoundPerson } from '@/components/people/NoticeNotFoundPerson'
import { PopoverSittingMember } from '@/components/people/PopoverSittingMember'
import { SectionPersonRecord } from '@/components/people/SectionPersonRecord'
import { SkeletonPerson } from '@/components/people/SkeletonPerson'
import { TextHandAliasNoteMarker } from '@/components/people/TextHandAliasNoteMarker'
import { TextPersonSummary } from '@/components/people/TextPersonSummary'
import { TextSpellingNoteMarker } from '@/components/people/TextSpellingNoteMarker'
import { SkeletonReportRows } from '@/components/reports/SkeletonReportRows'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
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
  PERSON_ID_TO_SEAT_NOTE,
  SPELLING_NOTE_NUMBER,
} from '@/constants/people/constants'
import { PersonBillsFilter, PersonReportFilter } from '@/constants/people/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useAllPersonBills } from '@/hooks/useAllPersonBills'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useFeedLink } from '@/hooks/useFeedLink'
import { getAssemblyNotes } from '@/lib/assemblyNote'
import { formatPersonTitleSuffix } from '@/lib/format'
import {
  countPersonBills,
  groupPersonBillsByParliament,
} from '@/lib/personBills'
import { formatOtherNames, getNameSpellings } from '@/lib/personName'
import { formatLatestPrintedOffice } from '@/lib/personSummary'
import {
  buildPersonFeedPath,
  buildPersonSlug,
  formatCount,
  getMembershipToPartyNote,
  isNotFoundError,
  isSittingMember,
  parsePersonSlug,
} from '@/lib/utils'
import type { QueryClient } from '@tanstack/react-query'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useEffect } from 'react'
import { z } from 'zod'

const personSearchSchema = z.object({
  filter: z
    .union([z.enum(PersonReportFilter), z.enum(PersonBillsFilter)])
    .optional()
    .catch(undefined),
  type: z.enum(ReportType).optional().catch(undefined),
})

// Started, not awaited: the router runs the loader when a reader rests on a
// person link, so the record is often in hand by the click, and a click still
// shows the page at once instead of waiting for these requests
function prefetchPersonRecord(queryClient: QueryClient, personSlug: string) {
  const { personId } = parsePersonSlug(personSlug)
  if (!(personId >= LOWEST_PERSON_ID)) return
  const request = { person_id: personId }
  void queryClient.prefetchQuery(getPersonQueryOptions(request))
  void queryClient.prefetchQuery(getPersonPrintedRangesQueryOptions(request))
  void queryClient.prefetchQuery(getAllParliamentsQueryOptions())
}

export const Route = createFileRoute('/people/$personSlug')({
  validateSearch: personSearchSchema,
  // The loader rides in the page's own chunk, so the query modules it starts
  // stay out of the JavaScript every first visit loads
  codeSplitGroupings: [['loader', 'component']],
  loader: ({ context, params }) =>
    prefetchPersonRecord(context.queryClient, params.personSlug),
  component: function PagePerson() {
    const { personSlug } = Route.useParams()
    const { filter, type } = Route.useSearch()
    const navigate = useNavigate()
    const { personId, slug } = parsePersonSlug(personSlug)
    const person = useGetPerson({ person_id: personId })
    const printedRanges = useGetPersonPrintedRanges({ person_id: personId })
    const parliaments = useGetAllParliaments()
    const legislativeAssemblies = parliaments.data?.legislative_assemblies ?? []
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
            bills.data.pages.flatMap((page) => page.bills),
            legislativeAssemblies
          )
        : undefined
    const canonicalSlug = person.data?.person_slug
    useDocumentTitle(
      person.data &&
        `${person.data.canonical_name}, ${formatPersonTitleSuffix(person.data.parliament_counts)}`
    )
    useFeedLink(
      person.data && buildPersonFeedPath(person.data.person_id),
      person.data?.canonical_name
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
      const reportCountText =
        reportFilter === PersonReportFilter.ASKED
          ? formatCount(reportCount, 'question', 'questions')
          : formatCount(reportCount, 'report', 'reports')
      return (
        <div className="space-y-4">
          {reports.hasNextPage && !reports.isFetchNextPageError && (
            <p role="status" className="text-muted-foreground text-sm">
              Showing {personReports.length.toLocaleString(NUMBER_LOCALE)} of{' '}
              {reportCountText}. More load as you scroll.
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
                bills.data.pages.flatMap((page) => page.bills),
                legislativeAssemblies
              )}
              legislativeAssemblies={legislativeAssemblies}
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
          legislativeAssemblies={legislativeAssemblies}
          personName={personName}
        />
      )
    }

    if (!(personId >= LOWEST_PERSON_ID)) return <NoticeNotFoundPerson />
    if (person.isLoading) {
      return (
        <SkeletonPerson
          personId={personId}
          filter={filter}
          type={type}
          onChangeTab={changeTab}
          onChangeType={changeType}
        />
      )
    }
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
    const seatNote = PERSON_ID_TO_SEAT_NOTE[data.person_id]
    const seatNoteNumber =
      firstPartyNoteNumber +
      membershipToPartyNote.size +
      (handAliasNote === undefined ? 0 : 1)
    const assemblyNotes = getAssemblyNotes(
      data.memberships,
      seatNoteNumber + (seatNote === undefined ? 0 : 1)
    )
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
          badge={isSittingMember(data.memberships) && <PopoverSittingMember />}
          description={
            <TextPersonSummary
              memberships={data.memberships}
              membershipToPartyNote={membershipToPartyNote}
              seatNote={seatNote}
              seatNoteNumber={seatNoteNumber}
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
                {nameVariants !== '' && `Also recorded as ${nameVariants}`}
              </p>
            )
          }
          titleAction={
            <>
              <ButtonCopyLink
                path={`/people/${buildPersonSlug(data.person_id, data.person_slug)}`}
              />
              <ButtonCopyFeedLink
                feedPath={buildPersonFeedPath(data.person_id)}
              />
            </>
          }
          breadcrumb={<BreadcrumbPerson name={data.canonical_name} />}
        />
        <SectionPersonRecord
          personId={data.person_id}
          personName={data.canonical_name}
          memberships={data.memberships}
          parliamentCounts={data.parliament_counts}
          nameSpellings={nameSpellings}
          membershipToPartyNote={membershipToPartyNote}
          handAliasNote={handAliasNote}
          seatNote={seatNote}
          seatNoteNumber={seatNoteNumber}
          assemblyNotes={assemblyNotes}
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
