import { useGetAllActs } from '@/api/acts/getAllActs'
import { useGetAllBudgets } from '@/api/budgets/getAllBudgets'
import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetAllPersons } from '@/api/people/getAllPersons'
import { useGetPerson } from '@/api/people/getPerson'
import { useGetSearchAbsentWords } from '@/api/search/getSearchAbsentWords'
import { useGetSearchReportMatches } from '@/api/search/getSearchReportMatches'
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
import { NoticeSearchPersonNotFound } from '@/components/search/NoticeSearchPersonNotFound'
import { SkeletonReportTextMatches } from '@/components/search/SkeletonReportTextMatches'
import { SkeletonSearchResults } from '@/components/search/SkeletonSearchResults'
import { TextReportMatchesLink } from '@/components/search/TextReportMatchesLink'
import { TextReportMatchesOpenedNote } from '@/components/search/TextReportMatchesOpenedNote'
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
import { AnalyticsEvent } from '@/constants/analytics/enums'
import {
  FILTER_ALL,
  NUMBER_LOCALE,
  PHONE_MEDIA_QUERY,
} from '@/constants/constants'
import { QUESTION_REPORT_TYPES } from '@/constants/reports/constants'
import { ReportType, ReportTypeGroup } from '@/constants/reports/enums'
import {
  JOINED_WORDS_NOTE,
  NEXT_PAGE_SKELETON_ROW_COUNT,
  NO_PERSON_ID,
  REPORT_MATCHES_HEADING,
  REPORT_MATCHES_PLURAL_NOUN,
  REPORTS_HEADING,
  SEARCH_WORDS_INPUT_ID,
  SEARCH_WORDS_MAX_LENGTH,
  SEARCH_WORDS_TOO_LONG_NOTICE,
  SPEECH_MATCHES_HEADING,
  SPEECHES_HEADING,
} from '@/constants/search/constants'
import { SearchSort, SearchTab } from '@/constants/search/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { usePersonMatches } from '@/hooks/usePersonMatches'
import { getNamedAct } from '@/lib/actName'
import { countEvent, countSearchResultClick } from '@/lib/analytics'
import { formatBudgetTitle } from '@/lib/budget'
import { getToday } from '@/lib/format'
import { getNamedPerson } from '@/lib/personName'
import {
  canOfferReportMatchesLink,
  canOpenReportMatchesForEmptySpeechList,
} from '@/lib/reportMatchesLink'
import {
  getNamedBudgetYear,
  getSingleUnquotedWord,
  getTrailingYear,
  hasPlainWordOutsideQuotes,
  hasRequiredWord,
  hasSearchOperator,
  hasSearchOperatorWord,
  isQueryOnlyExcludedWords,
  isSearchBeforeSpacedWords,
} from '@/lib/searchQuery'
import {
  getAbsentWordsNotice,
  getAddedSpellingsNotice,
} from '@/lib/spellingNotice'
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
  isSearchPersonNotFoundError,
  isSearchRateLimitedError,
  isSearchTimedOutError,
  isSearchTooManyAlternativesError,
  isSearchTooManyDistanceChecksError,
  isSearchWildcardInNegatedProximityError,
  isSearchWildcardRootTooShortError,
  mapFilterToSearchValue,
  removeConstituencySuffix,
} from '@/lib/utils'
import type { SearchReportType } from '@/types/search/interfaces'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useEffect, useRef, useState } from 'react'
import { z } from 'zod'

const EMPTY_TYPE_WITHOUT_MINISTRIES_DESCRIPTION =
  'The Ministry filter only applies to questions and Budget debates. Clear Ministry or change Type.'

function isBudgetType(type: SearchReportType): boolean {
  return type === ReportType.BUDGET || type === ReportTypeGroup.BILLS_AND_BUDGET
}

function isQuestionType(type: SearchReportType): boolean {
  return (
    type === ReportTypeGroup.QUESTION ||
    QUESTION_REPORT_TYPES.some((questionType) => questionType === type)
  )
}

function getSpeechesHeading(
  hasWords: boolean,
  personName: string | undefined,
  constituency: string | undefined,
  actTitle: string | undefined,
  ministryName: string | undefined,
  type: SearchReportType | undefined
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
    if (type !== undefined && isBudgetType(type)) {
      return `${SPEECHES_HEADING} in ${ministryName} Budget debates`
    }
    if (type === undefined || isQuestionType(type)) {
      return `${SPEECHES_HEADING} in questions to ${ministryName}`
    }
  }
  return SPEECHES_HEADING
}

const searchSearchSchema = z.object({
  q: z.string().optional(),
  parliament: z.coerce.number().int().min(0).optional(),
  from: z.iso.date().optional().catch(undefined),
  to: z.iso.date().optional().catch(undefined),
  type: z.union([z.enum(ReportTypeGroup), z.enum(ReportType)]).optional(),
  person: z.coerce.number().int().min(1).optional(),
  // NOTE: the address holds asked=true as text, and only a person gives it a meaning
  asked: z
    .preprocess((value) => (value === 'true' ? true : value), z.literal(true))
    .optional()
    .catch(undefined),
  constituency: z.string().trim().min(1).optional().catch(undefined),
  act: z.string().trim().min(1).optional().catch(undefined),
  ministry: z.string().trim().min(1).optional().catch(undefined),
  sort: z.enum(SearchSort).optional(),
  tab: z.enum(SearchTab).optional().catch(undefined),
})

const SEARCH_SKELETON_ROW_COUNT = 5

const SPEECH_SKELETON_SNIPPET_COUNT = 2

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
      asked,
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
    const askedBy = asked === true ? person : undefined
    const hasConstituency = constituency !== undefined
    const hasAct = act !== undefined
    const hasMinistry = ministry !== undefined
    const hasWords =
      words !== '' &&
      !(isQueryOnlyExcludedWords(words) && (hasPerson || hasConstituency))
    const hasWordFormsNote = hasWords && hasPlainWordOutsideQuotes(words)
    const exactWord = hasWords ? getSingleUnquotedWord(words) : undefined
    const chosenParliament = parliaments.data?.parliaments.find(
      (listedParliament) => listedParliament.parliament_number === parliament
    )
    const isTypeWithoutMinistries =
      hasMinistry &&
      type !== undefined &&
      !isBudgetType(type) &&
      !isQuestionType(type)
    const emptyDescription = isTypeWithoutMinistries
      ? EMPTY_TYPE_WITHOUT_MINISTRIES_DESCRIPTION
      : undefined
    const emptyNote =
      hasWords &&
      !isTypeWithoutMinistries &&
      isSearchBeforeSpacedWords(to, chosenParliament?.last_sitting_date)
        ? JOINED_WORDS_NOTE
        : undefined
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
    const typedBudgetYear =
      hasWords && !hasFilter ? getNamedBudgetYear(words) : undefined
    const budgets = useGetAllBudgets(
      typedBudgetYear === undefined ? undefined : {}
    )
    const namedBudgetYear = budgets.data?.financial_years.find(
      (financialYear) => financialYear === typedBudgetYear
    )
    const isWordsTooLong = words.length > SEARCH_WORDS_MAX_LENGTH
    const canSearch = (hasWords || hasFilter) && !isWordsTooLong
    // NOTE: a report title carries no seat, and the Act page already lists an Act's reports by title, so a seat or Act filter leaves only the speeches
    const canSearchReports =
      canSearch && !hasConstituency && !hasAct && (hasWords || !hasPerson)
    // NOTE: tab=titles is the address the Titles tab had, so an old link opens Report matches where that tab is offered
    const isReportMatchesChosen =
      tab === SearchTab.REPORTS ||
      (tab === SearchTab.TITLES && canSearchReports)
    const listedSort = hasWords
      ? (sort ?? SearchSort.DATE)
      : getSortWithoutWords(sort)
    // NOTE: with the paragraph tab open the request is there for its tab's count, which no sort changes, so a new paragraph sort asks for no new count
    const chosenReportMatchesSort = isReportMatchesChosen ? sort : undefined
    const reportMatchesSort = hasWords
      ? (chosenReportMatchesSort ?? SearchSort.RELEVANCE)
      : getSortWithoutWords(chosenReportMatchesSort)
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
      ministryName,
      type
    )
    const reportsHeading = hasWords ? REPORT_MATCHES_HEADING : REPORTS_HEADING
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
      asked_by: askedBy,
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
    // NOTE: the two lists share one database processor and slow each other down, so with the paragraph tab open Report matches waits until the paragraphs arrive or fail
    const isReportMatchesWaiting =
      !isReportMatchesChosen &&
      (speeches.isLoading || speeches.isPlaceholderData)
    const reportMatches = useGetSearchReportMatches(
      canSearchReports || (isReportMatchesChosen && canSearch)
        ? {
            q: words,
            parliament_number: parliament,
            date_from: from,
            date_to: to,
            report_type: type,
            ministry,
            person_id: person,
            asked_by: askedBy,
            act,
            sort: reportMatchesSort,
          }
        : undefined,
      isReportMatchesWaiting
    )
    // NOTE: beside the paragraphs, a count kept from an earlier search would read as this search's count
    const isReportMatchesCountFromEarlierSearch =
      !isReportMatchesChosen && reportMatches.isPlaceholderData
    // NOTE: a list kept from an earlier search decides until this search's lists arrive, so a page that opened Report matches does not show the empty speech list in between
    const isSpeechListEmpty =
      hasWords && speeches.data?.pages[0].results.length === 0
    // NOTE: the open Reports tab asks on its own empty list, so its message does not wait for the slower paragraphs
    const isReportMatchListEmpty =
      hasWords &&
      isReportMatchesChosen &&
      reportMatches.data?.pages[0].results.length === 0
    const isEitherListEmpty = isSpeechListEmpty || isReportMatchListEmpty
    const absentWords = useGetSearchAbsentWords(
      (isSpeechListEmpty && !speeches.isPlaceholderData) ||
        (isReportMatchListEmpty && !reportMatches.isPlaceholderData)
        ? { q: words }
        : undefined
    )
    // NOTE: as with Report matches, a failed try ends the wait, and the empty list shows its general words
    const isAbsentWordsPending =
      isEitherListEmpty &&
      absentWords.isPending &&
      absentWords.failureCount === 0
    const absentWordsNotice =
      isEitherListEmpty && absentWords.data
        ? getAbsentWordsNotice(words, absentWords.data.absent_words)
        : undefined
    const [answeredWords, setAnsweredWords] = useState<string>('')
    if (
      speeches.data &&
      !speeches.isPlaceholderData &&
      answeredWords !== words
    ) {
      setAnsweredWords(words)
    }
    // NOTE: a note above the results repeats the typed words, so it waits until none of them is known to be absent, rather than show and then go
    const isSearchNoteWaiting =
      speeches.isLoading ||
      (speeches.isPlaceholderData && answeredWords !== words) ||
      isAbsentWordsPending
    const isReportMatchesPending =
      reportMatches.isPending || reportMatches.isPlaceholderData
    const hasReportMatchRows =
      !isReportMatchesPending &&
      !reportMatches.isLoadingError &&
      (reportMatches.data?.pages[0].results.length ?? 0) > 0
    const emptySpeechListSearch = {
      words,
      hasConstituency,
      hasTab: tab !== undefined,
      hasSort: sort !== undefined,
      canSearchReports,
      isSpeechListEmpty,
    }
    // NOTE: the line above the opened reports names an absent word, so the list opens once that answer is in
    const isReportMatchesOpenedForEmptySpeechList =
      !isAbsentWordsPending &&
      canOpenReportMatchesForEmptySpeechList({
        ...emptySpeechListSearch,
        hasReportMatchRows,
      })
    // NOTE: Report matches opens only once its rows arrive, so until then the speech list keeps its skeleton and the tab moves once at most
    // NOTE: a failed try ends the wait, because the retries take seconds and the empty list with its link is ready meanwhile
    const isSpeechListHeld =
      isAbsentWordsPending ||
      (isReportMatchesPending &&
        reportMatches.failureCount === 0 &&
        canOpenReportMatchesForEmptySpeechList({
          ...emptySpeechListSearch,
          hasReportMatchRows: true,
        }))
    const isReportMatchesTab =
      isReportMatchesChosen || isReportMatchesOpenedForEmptySpeechList
    // NOTE: the Reports panel opens at relevance while paragraph results stay newest first
    const defaultSort = isReportMatchesTab
      ? SearchSort.RELEVANCE
      : SearchSort.DATE
    const resultSort = hasWords
      ? (sort ?? defaultSort)
      : getSortWithoutWords(sort)
    // NOTE: a sort chosen on the list Report matches opened for applies to that list, so the address keeps it open
    const sortedTab = isReportMatchesOpenedForEmptySpeechList
      ? SearchTab.REPORTS
      : tab
    const isEmptySpeechListCounted =
      isSpeechListEmpty && !speeches.isPlaceholderData && !isReportMatchesChosen
    const speechesRequestKey = JSON.stringify(speechesRequest)
    const countedEmptySpeechListKey = useRef<string | undefined>(undefined)

    useEffect(
      function countEmptySpeechList() {
        if (!isEmptySpeechListCounted) return
        if (countedEmptySpeechListKey.current === speechesRequestKey) return
        countedEmptySpeechListKey.current = speechesRequestKey
        countEvent(AnalyticsEvent.SEARCH_SPEECHES_EMPTY)
      },
      [isEmptySpeechListCounted, speechesRequestKey]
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
          asked: (values.person ?? undefined) === person ? asked : undefined,
          constituency: mapFilterToSearchValue(values.constituency.trim()),
          act,
          ministry: mapFilterToSearchValue(values.ministry),
          sort: values.sort === (sort ?? defaultSort) ? sort : values.sort,
          tab: values.sort === (sort ?? defaultSort) ? tab : sortedTab,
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

    function changeTab(nextTab: string) {
      void navigate({
        to: '/search',
        search: (previous) => ({
          ...previous,
          tab: nextTab as SearchTab,
        }),
        replace: true,
        resetScroll: false,
      })
    }

    function changeSort(nextSort: string) {
      void navigate({
        to: '/search',
        search: (previous) => ({
          ...previous,
          sort: nextSort as SearchSort,
          tab: sortedTab,
        }),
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
      if (isSearchNoteWaiting || absentWordsNotice !== undefined) return null
      if (namedAct !== undefined) {
        const { act: matchedAct, otherWords } = namedAct
        if (otherWords === '') {
          return (
            <TextSearchNote
              linkLabel={`See the Bills and debates on ${matchedAct.title}`}
              linkActCode={matchedAct.sso_code}
            />
          )
        }
        return (
          <TextSearchNote
            linkLabel={`Search debates on ${matchedAct.title} for "${otherWords}"`}
            linkSearch={{ q: otherWords, act: matchedAct.sso_code }}
          />
        )
      }
      if (namedPerson !== undefined) {
        const name = namedPerson.person.canonical_name
        return (
          <TextSearchNote
            linkLabel={`Search ${name}'s speeches for "${namedPerson.otherWords}"`}
            linkSearch={{
              q: namedPerson.otherWords,
              person: namedPerson.person.person_id,
            }}
          />
        )
      }
      // NOTE: the year note waits for the Budget years, so it never shows first and then gives way
      if (budgets.isLoading) return null
      if (namedBudgetYear !== undefined) {
        return (
          <TextSearchNote
            linkLabel={`See ${formatBudgetTitle(namedBudgetYear)}`}
            linkBudgetYear={namedBudgetYear}
          />
        )
      }
      if (trailingYear !== undefined) {
        const { otherWords, year } = trailingYear
        const lastDayOfYear = `${year}-12-31`
        return (
          <TextSearchNote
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
      if (speeches.isLoading || isLoadingPersonMatches || isSpeechListHeld)
        return (
          <SkeletonSearchResults
            rowCount={SEARCH_SKELETON_ROW_COUNT}
            snippetCount={SPEECH_SKELETON_SNIPPET_COUNT}
            hasCountLine
            hasWordFormsNote={hasWordFormsNote}
            exactWord={exactWord}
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
        if (isSearchPersonNotFoundError(speeches.error))
          return <NoticeSearchPersonNotFound />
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
            hasWordFormsNote={hasWordFormsNote}
            exactWord={exactWord}
            addedSpellingsNotice={getAddedSpellingsNotice(
              words,
              firstPage.added_forms
            )}
            absentWordsNotice={absentWordsNotice}
            highlightWords={hasWords ? words : undefined}
            totalCount={firstPage.total_count}
            isTotalCapped={firstPage.is_total_capped}
            sortControl={renderSortControl()}
            emptyDescription={emptyDescription}
            emptyAction={
              isTypeWithoutMinistries ? undefined : renderReportMatchesLink()
            }
            emptyNote={emptyNote}
          />
          <PaginationInfiniteScroll
            hasNextPage={speeches.hasNextPage && !speeches.isPlaceholderData}
            isFetchingNextPage={speeches.isFetchingNextPage}
            isFetchNextPageError={speeches.isFetchNextPageError}
            onLoadMore={loadMoreSpeeches}
            loadingRows={
              <SkeletonSearchResults
                rowCount={NEXT_PAGE_SKELETON_ROW_COUNT}
                snippetCount={SPEECH_SKELETON_SNIPPET_COUNT}
                hasCountLine={false}
                hasWordFormsNote={false}
                exactWord={undefined}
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

    function renderReportMatches() {
      if (
        reportMatches.isLoading ||
        isLoadingPersonMatches ||
        (isReportMatchListEmpty &&
          (reportMatches.isPlaceholderData || isAbsentWordsPending))
      )
        return hasWords ? (
          <SkeletonSearchResults
            rowCount={SEARCH_SKELETON_ROW_COUNT}
            snippetCount={1}
            hasCountLine
            hasWordFormsNote={hasWordFormsNote}
            exactWord={exactWord}
            pluralNoun={REPORT_MATCHES_PLURAL_NOUN}
            sortControl={renderSortControl()}
          />
        ) : (
          <SkeletonReportTextMatches sortControl={renderSortControl()} />
        )
      if (reportMatches.isLoadingError || !reportMatches.data) {
        if (isSearchMinistryNotFoundError(reportMatches.error))
          return <NoticeSearchMinistryNotFound ministry={ministry ?? ''} />
        if (isSearchPersonNotFoundError(reportMatches.error))
          return <NoticeSearchPersonNotFound />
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
      // NOTE: a phrase's count grows with the pages loaded, so it is read from the latest page
      const latestPage =
        reportMatches.data.pages[reportMatches.data.pages.length - 1]
      const results = reportMatches.data.pages.flatMap((page) => page.results)
      return (
        <ListReportTextMatches
          results={results}
          hasWords={hasWords}
          hasWordFormsNote={hasWordFormsNote}
          exactWord={exactWord}
          addedSpellingsNotice={getAddedSpellingsNotice(
            words,
            latestPage.added_forms
          )}
          absentWordsNotice={absentWordsNotice}
          highlightWords={hasWords ? words : undefined}
          totalCount={latestPage.total_count}
          isTotalCapped={latestPage.is_total_capped}
          sortControl={renderSortControl()}
          hasNextPage={
            reportMatches.hasNextPage && !reportMatches.isPlaceholderData
          }
          isFetchingNextPage={reportMatches.isFetchingNextPage}
          isFetchNextPageError={reportMatches.isFetchNextPageError}
          onLoadMore={loadMoreReportMatches}
          emptyDescription={emptyDescription}
          emptyNote={emptyNote}
        />
      )
    }

    // Both capped counts with the long labels overflow a 375 px phone
    function renderTabLabel(phoneLabel: string, label: string) {
      return (
        <>
          <span className="sm:hidden">{phoneLabel}</span>
          <span className="max-sm:hidden">{label}</span>
        </>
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
          value={isReportMatchesTab ? SearchTab.REPORTS : SearchTab.SPEECHES}
          onValueChange={changeTab}
          className="gap-4"
        >
          <TabsList variant="line">
            <TabsTrigger value={SearchTab.SPEECHES}>
              {hasWords
                ? renderTabLabel(SPEECHES_HEADING, SPEECH_MATCHES_HEADING)
                : SPEECHES_HEADING}
              {renderTabCount(speeches.data?.pages[0])}
            </TabsTrigger>
            <TabsTrigger value={SearchTab.REPORTS}>
              {hasWords
                ? renderTabLabel(REPORTS_HEADING, REPORT_MATCHES_HEADING)
                : REPORTS_HEADING}
              {isReportMatchesCountFromEarlierSearch
                ? null
                : renderTabCount(reportMatches.data?.pages.slice(-1)[0])}
            </TabsTrigger>
          </TabsList>
          <TabsContent value={SearchTab.SPEECHES}>
            <h2 className="sr-only">{speechesHeading}</h2>
            {renderSpeeches()}
          </TabsContent>
          <TabsContent value={SearchTab.REPORTS} className="space-y-4">
            <h2 className="sr-only">{reportsHeading}</h2>
            {isReportMatchesOpenedForEmptySpeechList &&
              (absentWordsNotice !== undefined || !hasRequiredWord(words)) && (
                <TextReportMatchesOpenedNote
                  absentWordsNotice={absentWordsNotice}
                />
              )}
            {renderReportMatches()}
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
      <div className="space-y-8" onClick={countSearchResultClick}>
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
