import { useGetAllActs } from '@/api/acts/getAllActs'
import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetAllPersons } from '@/api/people/getAllPersons'
import { useGetPerson } from '@/api/people/getPerson'
import { useGetSearchReportMatches } from '@/api/search/getSearchReportMatches'
import { useGetSearchReports } from '@/api/search/getSearchReports'
import type {
  GetSearchSpeechesRequest,
  GetSearchSpeechesResponse,
} from '@/api/search/getSearchSpeeches'
import { useGetSearchSpeeches } from '@/api/search/getSearchSpeeches'
import { PageHeader } from '@/components/layout/PageHeader'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import type { FormSearchValues } from '@/components/search/FormSearch'
import { FormSearch } from '@/components/search/FormSearch'
import { FormSearchSort } from '@/components/search/FormSearchSort'
import { ListActiveFilters } from '@/components/search/ListActiveFilters'
import { ListPersonMatches } from '@/components/search/ListPersonMatches'
import { ListReportMatches } from '@/components/search/ListReportMatches'
import { ListReportTextMatches } from '@/components/search/ListReportTextMatches'
import { ListSpeechMatches } from '@/components/search/ListSpeechMatches'
import { NoticeErrorParliaments } from '@/components/search/NoticeErrorParliaments'
import { NoticeErrorSearch } from '@/components/search/NoticeErrorSearch'
import { NoticeErrorSearchBusy } from '@/components/search/NoticeErrorSearchBusy'
import { NoticeErrorSearchConnectorWithoutOperand } from '@/components/search/NoticeErrorSearchConnectorWithoutOperand'
import { NoticeErrorSearchExcludedWordsOnly } from '@/components/search/NoticeErrorSearchExcludedWordsOnly'
import { NoticeErrorSearchRateLimited } from '@/components/search/NoticeErrorSearchRateLimited'
import { NoticeErrorSearchTimedOut } from '@/components/search/NoticeErrorSearchTimedOut'
import { NoticeErrorSearchTooManyAlternatives } from '@/components/search/NoticeErrorSearchTooManyAlternatives'
import { NoticeErrorSearchTooManyDistanceChecks } from '@/components/search/NoticeErrorSearchTooManyDistanceChecks'
import { NoticeErrorSearchWildcardInNegatedProximity } from '@/components/search/NoticeErrorSearchWildcardInNegatedProximity'
import { NoticeErrorSearchWildcardRootTooShort } from '@/components/search/NoticeErrorSearchWildcardRootTooShort'
import { NoticeSearchActNotFound } from '@/components/search/NoticeSearchActNotFound'
import { NoticeSearchConstituencyNotFound } from '@/components/search/NoticeSearchConstituencyNotFound'
import { NoticeSearchMinistryNotFound } from '@/components/search/NoticeSearchMinistryNotFound'
import { SkeletonSearchResults } from '@/components/search/SkeletonSearchResults'
import { TextReportMatchesLink } from '@/components/search/TextReportMatchesLink'
import { TextSearchNote } from '@/components/search/TextSearchNote'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  FILTER_ALL,
  NUMBER_LOCALE,
  PHONE_MEDIA_QUERY,
} from '@/constants/constants'
import { ReportType } from '@/constants/reports/enums'
import {
  NO_PERSON_ID,
  REPORT_MATCHES_PLURAL_NOUN,
  REPORTS_HEADING,
  SEARCH_WORDS_INPUT_ID,
  SEARCH_WORDS_MAX_LENGTH,
  SEARCH_WORDS_TOO_LONG_NOTICE,
  SPEECH_MATCHES_HEADING,
  SPEECHES_HEADING,
  TITLE_MATCHES_HEADING,
} from '@/constants/search/constants'
import { SearchSort, SearchTab } from '@/constants/search/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { usePersonMatches } from '@/hooks/usePersonMatches'
import { getNamedAct } from '@/lib/actName'
import { getToday } from '@/lib/format'
import { getNamedPerson } from '@/lib/personName'
import { canOfferReportMatchesLink } from '@/lib/reportMatchesLink'
import {
  getSingleUnquotedWord,
  getTrailingYear,
  hasSearchOperator,
  hasSearchOperatorWord,
  isQueryOnlyExcludedWords,
} from '@/lib/searchQuery'
import {
  getActTitle,
  getIsoDateYear,
  getMinistryName,
  getSortWithoutWords,
  isActNotFoundError,
  isSearchBusyError,
  isSearchConnectorWithoutOperandError,
  isSearchConstituencyNotFoundError,
  isSearchExcludedWordsOnlyError,
  isSearchMinistryNotFoundError,
  isSearchRateLimitedError,
  isSearchTimedOutError,
  isSearchTooManyAlternativesError,
  isSearchTooManyDistanceChecksError,
  isSearchWildcardInNegatedProximityError,
  isSearchWildcardRootTooShortError,
  mapFilterToSearchValue,
  removeConstituencySuffix,
} from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { z } from 'zod'

function getSpeechesHeading(
  hasWords: boolean,
  personName: string | undefined,
  constituency: string | undefined,
  actTitle: string | undefined,
  ministryName: string | undefined
): string {
  if (hasWords) return SPEECH_MATCHES_HEADING
  if (personName !== undefined) return `${SPEECHES_HEADING} by ${personName}`
  if (constituency !== undefined) {
    return `${SPEECHES_HEADING} by members for ${constituency}`
  }
  if (actTitle !== undefined) {
    return `${SPEECHES_HEADING} in debates on ${actTitle}`
  }
  if (ministryName !== undefined) {
    return `${SPEECHES_HEADING} in questions to ${ministryName}`
  }
  return SPEECHES_HEADING
}

const searchSearchSchema = z.object({
  q: z.string().optional(),
  parliament: z.coerce.number().int().min(0).optional(),
  from: z.iso.date().optional().catch(undefined),
  to: z.iso.date().optional().catch(undefined),
  type: z.enum(ReportType).optional(),
  person: z.coerce.number().int().min(1).optional(),
  constituency: z.string().trim().min(1).optional().catch(undefined),
  act: z.string().trim().min(1).optional().catch(undefined),
  ministry: z.string().trim().min(1).optional().catch(undefined),
  sort: z.enum(SearchSort).optional(),
  tab: z.enum(SearchTab).optional().catch(undefined),
})

const SEARCH_SKELETON_ROW_COUNT = 5

const NEXT_PAGE_SKELETON_ROW_COUNT = 3

export const Route = createFileRoute('/search')({
  validateSearch: searchSearchSchema,
  component: function PageSearch() {
    const {
      q,
      parliament,
      from,
      to,
      type,
      person,
      constituency,
      act,
      ministry,
      sort,
      tab,
    } = Route.useSearch()
    const navigate = useNavigate()
    const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
    const parliaments = useGetAllParliaments()
    const personDetail = useGetPerson({ person_id: person ?? NO_PERSON_ID })
    const words = q?.trim() ?? ''
    const hasPerson = person !== undefined
    const hasConstituency = constituency !== undefined
    const hasAct = act !== undefined
    const hasMinistry = ministry !== undefined
    const hasWords =
      words !== '' &&
      !(isQueryOnlyExcludedWords(words) && (hasPerson || hasConstituency))
    const exactWord = hasWords ? getSingleUnquotedWord(words) : undefined
    const today = getToday()
    const trailingYear =
      hasWords && parliament === undefined && !from && !to
        ? getTrailingYear(words, getIsoDateYear(today))
        : undefined
    const { isLoadingPersonMatches } = usePersonMatches(words, hasPerson)
    const canNamePerson = hasWords && !hasPerson && !hasSearchOperator(words)
    const allPersons = useGetAllPersons(canNamePerson ? {} : undefined)
    const namedPerson =
      canNamePerson && allPersons.data
        ? getNamedPerson(words, allPersons.data.persons)
        : undefined
    const hasFilter =
      parliament !== undefined ||
      !!from ||
      !!to ||
      type !== undefined ||
      hasPerson ||
      hasConstituency ||
      hasAct ||
      hasMinistry
    const isWordsTooLong = words.length > SEARCH_WORDS_MAX_LENGTH
    const canSearch = (hasWords || hasFilter) && !isWordsTooLong
    // NOTE: a report title carries no seat, and the Act page already lists an Act's reports by title, so a seat or Act filter leaves only the speeches
    const canSearchReports =
      canSearch && !hasConstituency && !hasAct && (hasWords || !hasPerson)
    const isReportMatchesTab = tab === SearchTab.REPORTS
    // NOTE: the Reports panel opens at relevance while paragraph results stay newest first
    const defaultSort = isReportMatchesTab
      ? SearchSort.RELEVANCE
      : SearchSort.DATE
    const resultSort = hasWords
      ? (sort ?? defaultSort)
      : getSortWithoutWords(sort)
    const listedSort = hasWords
      ? (sort ?? SearchSort.DATE)
      : getSortWithoutWords(sort)
    const personName = personDetail.data?.canonical_name
    const canNameAct = hasWords && !hasAct && !hasSearchOperatorWord(words)
    const acts = useGetAllActs(hasAct || canNameAct ? {} : undefined)
    const actTitle = act === undefined ? undefined : getActTitle(acts.data, act)
    const namedAct =
      canNameAct && acts.data ? getNamedAct(words, acts.data.acts) : undefined
    const ministries = useGetAllMinistries(hasMinistry ? {} : undefined)
    const ministryName =
      ministry === undefined
        ? undefined
        : getMinistryName(ministries.data, ministry)
    const speechesHeading = getSpeechesHeading(
      hasWords,
      personName,
      constituency,
      actTitle,
      ministryName
    )
    const reportsHeading = hasWords ? TITLE_MATCHES_HEADING : REPORTS_HEADING
    useDocumentTitle(
      ...(hasWords
        ? [words, 'Search']
        : hasPerson || hasConstituency || hasAct || hasMinistry
          ? [speechesHeading, 'Search']
          : ['Search'])
    )
    const speechesRequest: GetSearchSpeechesRequest = {
      q: words,
      parliament_number: parliament,
      date_from: from,
      date_to: to,
      report_type: type,
      person_id: person,
      constituency:
        constituency === undefined
          ? undefined
          : removeConstituencySuffix(constituency),
      act,
      ministry,
      sort: listedSort,
    }
    const speeches = useGetSearchSpeeches(
      canSearch ? speechesRequest : undefined
    )
    const reports = useGetSearchReports(
      canSearchReports
        ? {
            q: words,
            parliament_number: parliament,
            date_from: from,
            date_to: to,
            report_type: type,
            is_text_available: hasPerson ? false : undefined,
            ministry,
            sort: listedSort,
          }
        : undefined
    )
    const reportMatches = useGetSearchReportMatches(
      isReportMatchesTab && canSearch
        ? {
            q: words,
            parliament_number: parliament,
            date_from: from,
            date_to: to,
            report_type: type,
            ministry,
            person_id: person,
            act,
            sort: resultSort,
          }
        : undefined
    )

    function retryParliaments() {
      void parliaments.refetch()
    }

    function retrySpeeches() {
      void speeches.refetch()
    }

    function retryReportMatches() {
      void reportMatches.refetch()
    }

    function retryReports() {
      void reports.refetch()
    }

    function applySearch(values: FormSearchValues) {
      const parliamentValue = mapFilterToSearchValue(values.parliament)
      void navigate({
        to: '/search',
        search: {
          q: values.q.trim() === '' ? undefined : values.q.trim(),
          parliament:
            parliamentValue === undefined ? undefined : Number(parliamentValue),
          from: mapFilterToSearchValue(values.from),
          to: mapFilterToSearchValue(values.to),
          type: values.type === FILTER_ALL ? undefined : values.type,
          person: values.person ?? undefined,
          constituency: mapFilterToSearchValue(values.constituency.trim()),
          act,
          ministry: mapFilterToSearchValue(values.ministry),
          sort: values.sort === (sort ?? defaultSort) ? sort : values.sort,
          tab,
        },
      })
    }

    function clearFilters() {
      document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
      void navigate({
        to: '/search',
        search: {
          q,
          sort,
          tab,
        },
      })
    }

    function loadMoreSpeeches() {
      void speeches.fetchNextPage()
    }

    function loadMoreReportMatches() {
      void reportMatches.fetchNextPage()
    }

    function loadMoreReports() {
      void reports.fetchNextPage()
    }

    function changeTab(nextTab: string) {
      void navigate({
        to: '/search',
        search: (previous) => ({
          ...previous,
          tab:
            nextTab === SearchTab.SPEECHES ? undefined : (nextTab as SearchTab),
        }),
        resetScroll: false,
      })
    }

    function changeSort(nextSort: string) {
      void navigate({
        to: '/search',
        search: (previous) => ({ ...previous, sort: nextSort as SearchSort }),
        resetScroll: false,
      })
    }

    function renderSortControl() {
      return isPhone ? (
        <FormSearchSort
          value={resultSort}
          hasWords={hasWords}
          onChange={changeSort}
          className="w-44"
        />
      ) : undefined
    }

    function renderSearchTimedOut() {
      return (
        <>
          {renderSortControl()}
          <NoticeErrorSearchTimedOut />
        </>
      )
    }

    function renderSearchNote() {
      if (namedAct !== undefined) {
        const { act: matchedAct, typedName, otherWords, isBill } = namedAct
        const note = isBill
          ? `Searching for "${typedName}" finds mentions, not necessarily debates on the Act the Bill would create or amend.`
          : `Searching for "${typedName}" finds mentions of the name, not necessarily the debates on its Bills.`
        if (otherWords === '') {
          return (
            <TextSearchNote
              note={note}
              linkLabel={`See the Bills and debates on ${matchedAct.title}`}
              linkActCode={matchedAct.sso_code}
            />
          )
        }
        return (
          <TextSearchNote
            note={note}
            linkLabel={`Search debates on ${matchedAct.title} for "${otherWords}"`}
            linkSearch={{ q: otherWords, act: matchedAct.sso_code }}
          />
        )
      }
      if (namedPerson !== undefined) {
        const name = namedPerson.person.canonical_name
        return (
          <TextSearchNote
            note={`Searching for "${name}" finds mentions of the name, not necessarily speeches by that person.`}
            linkLabel={`Search ${name}'s speeches for the remaining words`}
            linkSearch={{
              q: namedPerson.otherWords,
              person: namedPerson.person.person_id,
            }}
          />
        )
      }
      if (trailingYear !== undefined) {
        const { otherWords, year } = trailingYear
        const lastDayOfYear = `${year}-12-31`
        return (
          <TextSearchNote
            note={`Searching for "${year}" finds mentions of the year, not necessarily debates held in ${year}.`}
            linkLabel={`Search ${year} sittings for "${otherWords}"`}
            linkSearch={{
              q: otherWords,
              from: `${year}-01-01`,
              to: lastDayOfYear > today ? today : lastDayOfYear,
            }}
          />
        )
      }
      return null
    }

    // NOTE: one suggestion a page, so the link shows only when no note shows
    function renderReportMatchesLink() {
      return canOfferReportMatchesLink(words, hasConstituency) &&
        renderSearchNote() === null ? (
        <TextReportMatchesLink />
      ) : undefined
    }

    // The form stays mounted while the Parliaments load, so a reader who
    // starts typing before they arrive keeps the field and what they typed
    function renderForm() {
      if (
        !parliaments.isLoading &&
        (parliaments.isLoadingError || !parliaments.data)
      ) {
        return (
          <NoticeErrorParliaments
            onRetry={retryParliaments}
            isRetrying={parliaments.isRefetching}
          />
        )
      }
      return (
        <FormSearch
          defaultValues={{
            q: q ?? '',
            parliament:
              parliament === undefined ? FILTER_ALL : String(parliament),
            type: type ?? FILTER_ALL,
            from: from ?? '',
            to: to ?? '',
            person: person ?? null,
            constituency: constituency ?? '',
            ministry: ministry ?? '',
            act: act ?? '',
            sort: sort ?? defaultSort,
          }}
          parliaments={parliaments.data?.parliaments ?? []}
          legislativeAssemblies={parliaments.data?.legislative_assemblies ?? []}
          onSubmit={applySearch}
        />
      )
    }

    function renderSpeeches() {
      if (speeches.isLoading || isLoadingPersonMatches)
        return (
          <SkeletonSearchResults
            rowCount={SEARCH_SKELETON_ROW_COUNT}
            hasCountLine
            hasWordFormsNote={hasWords}
            exactWord={exactWord}
            hasSnippets
            pluralNoun={hasWords ? 'paragraph matches' : 'paragraphs'}
            sortControl={renderSortControl()}
          />
        )
      if (speeches.isLoadingError || !speeches.data) {
        if (isActNotFoundError(speeches.error))
          return <NoticeSearchActNotFound act={act ?? ''} />
        if (isSearchConstituencyNotFoundError(speeches.error))
          return (
            <NoticeSearchConstituencyNotFound
              constituency={constituency ?? ''}
            />
          )
        if (isSearchMinistryNotFoundError(speeches.error))
          return <NoticeSearchMinistryNotFound ministry={ministry ?? ''} />
        if (isSearchTimedOutError(speeches.error)) return renderSearchTimedOut()
        if (isSearchExcludedWordsOnlyError(speeches.error))
          return <NoticeErrorSearchExcludedWordsOnly />
        if (isSearchTooManyAlternativesError(speeches.error))
          return <NoticeErrorSearchTooManyAlternatives />
        if (isSearchConnectorWithoutOperandError(speeches.error))
          return <NoticeErrorSearchConnectorWithoutOperand />
        if (isSearchWildcardRootTooShortError(speeches.error))
          return <NoticeErrorSearchWildcardRootTooShort />
        if (isSearchTooManyDistanceChecksError(speeches.error))
          return <NoticeErrorSearchTooManyDistanceChecks />
        if (isSearchWildcardInNegatedProximityError(speeches.error))
          return <NoticeErrorSearchWildcardInNegatedProximity />
        if (isSearchBusyError(speeches.error)) {
          return (
            <NoticeErrorSearchBusy
              onRetry={retrySpeeches}
              isRetrying={speeches.isRefetching}
            />
          )
        }
        if (isSearchRateLimitedError(speeches.error)) {
          return (
            <NoticeErrorSearchRateLimited
              onRetry={retrySpeeches}
              isRetrying={speeches.isRefetching}
            />
          )
        }
        return (
          <NoticeErrorSearch
            onRetry={retrySpeeches}
            isRetrying={speeches.isRefetching}
          />
        )
      }
      const [firstPage] = speeches.data.pages
      return (
        <div className="space-y-4">
          <ListSpeechMatches
            results={speeches.data.pages.flatMap((page) => page.results)}
            searchRequest={speechesRequest}
            hasWords={hasWords}
            exactWord={exactWord}
            highlightWords={hasWords ? words : undefined}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
            sortControl={renderSortControl()}
            emptyAction={renderReportMatchesLink()}
          />
          <PaginationInfiniteScroll
            hasNextPage={speeches.hasNextPage && !speeches.isPlaceholderData}
            isFetchingNextPage={speeches.isFetchingNextPage}
            isFetchNextPageError={speeches.isFetchNextPageError}
            onLoadMore={loadMoreSpeeches}
            loadingRows={
              <SkeletonSearchResults
                rowCount={NEXT_PAGE_SKELETON_ROW_COUNT}
                hasCountLine={false}
                hasWordFormsNote={false}
                exactWord={undefined}
                hasSnippets
              />
            }
            // NOTE: the pages hold every report among the counted matches, and a report's other matches open under it, so only a capped count leaves matches out
            shownCount={firstPage.total_count}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
          />
        </div>
      )
    }

    function renderReports() {
      if (reports.isLoading || isLoadingPersonMatches)
        return (
          <SkeletonSearchResults
            rowCount={SEARCH_SKELETON_ROW_COUNT}
            hasCountLine
            hasWordFormsNote={hasWords}
            exactWord={exactWord}
            hasSnippets={false}
            pluralNoun={hasWords ? 'title matches' : 'reports'}
            sortControl={renderSortControl()}
          />
        )
      if (reports.isLoadingError || !reports.data) {
        if (isSearchMinistryNotFoundError(reports.error))
          return <NoticeSearchMinistryNotFound ministry={ministry ?? ''} />
        if (isSearchTimedOutError(reports.error)) return renderSearchTimedOut()
        if (isSearchExcludedWordsOnlyError(reports.error))
          return <NoticeErrorSearchExcludedWordsOnly />
        if (isSearchTooManyAlternativesError(reports.error))
          return <NoticeErrorSearchTooManyAlternatives />
        if (isSearchConnectorWithoutOperandError(reports.error))
          return <NoticeErrorSearchConnectorWithoutOperand />
        if (isSearchWildcardRootTooShortError(reports.error))
          return <NoticeErrorSearchWildcardRootTooShort />
        if (isSearchTooManyDistanceChecksError(reports.error))
          return <NoticeErrorSearchTooManyDistanceChecks />
        if (isSearchWildcardInNegatedProximityError(reports.error))
          return <NoticeErrorSearchWildcardInNegatedProximity />
        if (isSearchBusyError(reports.error)) {
          return (
            <NoticeErrorSearchBusy
              onRetry={retryReports}
              isRetrying={reports.isRefetching}
            />
          )
        }
        if (isSearchRateLimitedError(reports.error)) {
          return (
            <NoticeErrorSearchRateLimited
              onRetry={retryReports}
              isRetrying={reports.isRefetching}
            />
          )
        }
        return (
          <NoticeErrorSearch
            onRetry={retryReports}
            isRetrying={reports.isRefetching}
          />
        )
      }
      const [firstPage] = reports.data.pages
      const results = reports.data.pages.flatMap((page) => page.results)
      return (
        <div className="space-y-4">
          <ListReportMatches
            results={results}
            hasWords={hasWords}
            exactWord={exactWord}
            highlightWords={hasWords ? words : undefined}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
            sortControl={renderSortControl()}
          />
          <PaginationInfiniteScroll
            hasNextPage={reports.hasNextPage && !reports.isPlaceholderData}
            isFetchingNextPage={reports.isFetchingNextPage}
            isFetchNextPageError={reports.isFetchNextPageError}
            onLoadMore={loadMoreReports}
            loadingRows={
              <SkeletonSearchResults
                rowCount={NEXT_PAGE_SKELETON_ROW_COUNT}
                hasCountLine={false}
                hasWordFormsNote={false}
                exactWord={undefined}
                hasSnippets={false}
              />
            }
            shownCount={results.length}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
          />
        </div>
      )
    }

    function renderReportMatches() {
      if (reportMatches.isLoading || isLoadingPersonMatches)
        return (
          <SkeletonSearchResults
            rowCount={SEARCH_SKELETON_ROW_COUNT}
            hasCountLine
            hasWordFormsNote={hasWords}
            exactWord={exactWord}
            hasSnippets={false}
            pluralNoun={REPORT_MATCHES_PLURAL_NOUN}
            sortControl={renderSortControl()}
          />
        )
      if (reportMatches.isLoadingError || !reportMatches.data) {
        if (isSearchMinistryNotFoundError(reportMatches.error))
          return <NoticeSearchMinistryNotFound ministry={ministry ?? ''} />
        if (isActNotFoundError(reportMatches.error))
          return <NoticeSearchActNotFound act={act ?? ''} />
        if (isSearchTimedOutError(reportMatches.error))
          return renderSearchTimedOut()
        if (isSearchExcludedWordsOnlyError(reportMatches.error))
          return <NoticeErrorSearchExcludedWordsOnly />
        if (isSearchTooManyAlternativesError(reportMatches.error))
          return <NoticeErrorSearchTooManyAlternatives />
        if (isSearchConnectorWithoutOperandError(reportMatches.error))
          return <NoticeErrorSearchConnectorWithoutOperand />
        if (isSearchWildcardRootTooShortError(reportMatches.error))
          return <NoticeErrorSearchWildcardRootTooShort />
        if (isSearchTooManyDistanceChecksError(reportMatches.error))
          return <NoticeErrorSearchTooManyDistanceChecks />
        if (isSearchWildcardInNegatedProximityError(reportMatches.error))
          return <NoticeErrorSearchWildcardInNegatedProximity />
        if (isSearchBusyError(reportMatches.error)) {
          return (
            <NoticeErrorSearchBusy
              onRetry={retryReportMatches}
              isRetrying={reportMatches.isRefetching}
            />
          )
        }
        if (isSearchRateLimitedError(reportMatches.error)) {
          return (
            <NoticeErrorSearchRateLimited
              onRetry={retryReportMatches}
              isRetrying={reportMatches.isRefetching}
            />
          )
        }
        return (
          <NoticeErrorSearch
            onRetry={retryReportMatches}
            isRetrying={reportMatches.isRefetching}
          />
        )
      }
      const [firstPage] = reportMatches.data.pages
      const results = reportMatches.data.pages.flatMap((page) => page.results)
      return (
        <div className="space-y-4">
          <ListReportTextMatches
            results={results}
            hasWords={hasWords}
            exactWord={exactWord}
            highlightWords={hasWords ? words : undefined}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
            sortControl={renderSortControl()}
          />
          <PaginationInfiniteScroll
            hasNextPage={
              reportMatches.hasNextPage && !reportMatches.isPlaceholderData
            }
            isFetchingNextPage={reportMatches.isFetchingNextPage}
            isFetchNextPageError={reportMatches.isFetchNextPageError}
            onLoadMore={loadMoreReportMatches}
            loadingRows={
              <SkeletonSearchResults
                rowCount={NEXT_PAGE_SKELETON_ROW_COUNT}
                hasCountLine={false}
                hasWordFormsNote={false}
                exactWord={undefined}
                hasSnippets={false}
              />
            }
            shownCount={results.length}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
          />
        </div>
      )
    }

    function renderTabCount(
      firstPage:
        | Pick<GetSearchSpeechesResponse, 'total_count' | 'is_total_capped'>
        | undefined
    ) {
      if (firstPage === undefined) return null
      const count = firstPage.total_count.toLocaleString(NUMBER_LOCALE)
      return (
        <span className="text-muted-foreground tabular-nums">
          {firstPage.is_total_capped ? `${count}+` : count}
        </span>
      )
    }

    function renderResults() {
      if (isReportMatchesTab && !canSearchReports) {
        return (
          <section
            aria-labelledby="report-matches-heading"
            className="space-y-4"
          >
            <h2
              id="report-matches-heading"
              className="font-serif text-xl lg:text-2xl"
            >
              {REPORTS_HEADING}
            </h2>
            {renderReportMatches()}
          </section>
        )
      }
      return canSearchReports ? (
        <Tabs
          value={tab ?? SearchTab.SPEECHES}
          onValueChange={changeTab}
          className="gap-4"
        >
          <TabsList variant="line">
            <TabsTrigger value={SearchTab.SPEECHES}>
              {hasWords ? SPEECH_MATCHES_HEADING : SPEECHES_HEADING}
              {renderTabCount(speeches.data?.pages[0])}
            </TabsTrigger>
            <TabsTrigger value={SearchTab.TITLES}>
              {reportsHeading}
              {renderTabCount(reports.data?.pages[0])}
            </TabsTrigger>
          </TabsList>
          <TabsContent value={SearchTab.SPEECHES}>
            <h2 className="sr-only">{speechesHeading}</h2>
            {renderSpeeches()}
          </TabsContent>
          <TabsContent value={SearchTab.REPORTS}>
            <h2 className="sr-only">{REPORTS_HEADING}</h2>
            {renderReportMatches()}
          </TabsContent>
          <TabsContent value={SearchTab.TITLES}>
            <h2 className="sr-only">{reportsHeading}</h2>
            {renderReports()}
          </TabsContent>
        </Tabs>
      ) : (
        <section aria-labelledby="speech-matches-heading" className="space-y-4">
          <h2
            id="speech-matches-heading"
            className="font-serif text-xl lg:text-2xl"
          >
            {speechesHeading}
          </h2>
          {renderSpeeches()}
        </section>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Search"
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
                  <BreadcrumbPage>Search</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        {renderForm()}
        <ListActiveFilters onClearFilters={clearFilters} />
        {isWordsTooLong && (
          <p className="text-destructive text-sm">
            {SEARCH_WORDS_TOO_LONG_NOTICE}
          </p>
        )}
        {!isWordsTooLong && (
          <ListPersonMatches words={words} hasPerson={hasPerson} />
        )}
        {canSearch && renderSearchNote()}
        {canSearch && renderResults()}
      </div>
    )
  },
})
