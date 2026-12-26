import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetAllDivisions } from '@/api/divisions/getAllDivisions'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetSearchDivisions } from '@/api/search/getSearchDivisions'
import type { FormFilterDivisionsValues } from '@/components/divisions/FormFilterDivisions'
import { FormFilterDivisions } from '@/components/divisions/FormFilterDivisions'
import { ListDivisionMatches } from '@/components/divisions/ListDivisionMatches'
import { NoticeErrorDivisions } from '@/components/divisions/NoticeErrorDivisions'
import { SkeletonDivisions } from '@/components/divisions/SkeletonDivisions'
import { TextDivisionWordFormsNote } from '@/components/divisions/TextDivisionWordFormsNote'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import {
  FILTER_ALL,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
} from '@/constants/constants'
import {
  DEBATE_SEARCH_DELAY_MS,
  DEBATE_WORDS_MIN_LENGTH,
} from '@/constants/divisions/constants'
import { DivisionCountFilter } from '@/constants/divisions/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useSettledText } from '@/hooks/useSettledText'
import {
  findLegislativeAssembly,
  findLegislativeAssemblyByDate,
  findLegislativeAssemblyByDateRange,
  formatLegislativeAssemblyOption,
  parseLegislativeAssemblyOption,
} from '@/lib/legislativeAssemblies'
import {
  getSingleUnquotedWord,
  hasPlainWordOutsideQuotes,
} from '@/lib/searchQuery'
import {
  formatCount,
  isDateInRange,
  isEveryWordMatched,
  mapFilterToSearchValue,
  splitIntoWords,
} from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { Vote } from 'lucide-react'
import { useState } from 'react'
import { z } from 'zod'

const divisionsSearchSchema = z.object({
  title: z.string().optional(),
  parliament: z.coerce.number().int().min(0).optional(),
  from: z.iso.date().optional().catch(undefined),
  to: z.iso.date().optional().catch(undefined),
  noes: z.enum(DivisionCountFilter).optional().catch(undefined),
})

interface DivisionFilters {
  parliament: number | undefined
  from: string | undefined
  to: string | undefined
  noes: DivisionCountFilter | undefined
}

function isMatchingCount(
  count: number | null,
  countFilter: DivisionCountFilter | undefined
): boolean {
  if (countFilter === undefined) return true
  const hasCount = count !== null && count > 0
  return countFilter === DivisionCountFilter.WITH ? hasCount : !hasCount
}

function isMatchingDivision(
  division: DivisionData,
  filters: DivisionFilters
): boolean {
  return (
    (filters.parliament === undefined ||
      division.parliament_number === filters.parliament) &&
    isDateInRange(division.sitting_date, filters.from, filters.to) &&
    isMatchingCount(division.noes, filters.noes)
  )
}

function getParliamentsWithDivisions(
  parliaments: ParliamentData[],
  divisions: DivisionData[],
  selectedParliament: number | undefined
): ParliamentData[] {
  const parliamentNumbers = new Set(
    divisions.map((division) => division.parliament_number)
  )
  return parliaments
    .filter(
      (parliament) =>
        parliamentNumbers.has(parliament.parliament_number) &&
        (parliament.parliament_number !==
          LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
          selectedParliament === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
    )
    .sort((first, second) => second.parliament_number - first.parliament_number)
}

function getParliamentFilterValue(
  parliament: number | undefined,
  legislativeAssembly: LegislativeAssemblyData | undefined
): string {
  if (legislativeAssembly !== undefined)
    return formatLegislativeAssemblyOption(legislativeAssembly.election_year)
  return parliament === undefined ? FILTER_ALL : String(parliament)
}

function getLegislativeAssembliesWithDivisions(
  legislativeAssemblies: LegislativeAssemblyData[],
  divisions: DivisionData[]
): LegislativeAssemblyData[] {
  const electionYears = new Set(
    divisions.map(
      (division) =>
        findLegislativeAssemblyByDate(
          legislativeAssemblies,
          division.sitting_date
        )?.election_year
    )
  )
  return legislativeAssemblies
    .filter((legislativeAssembly) =>
      electionYears.has(legislativeAssembly.election_year)
    )
    .sort((first, second) => second.election_year - first.election_year)
}

export const Route = createFileRoute('/divisions')({
  validateSearch: divisionsSearchSchema,
  component: function PageDivisions() {
    useDocumentTitle('Recorded votes')
    const { title, parliament, from, to, noes } = Route.useSearch()
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const divisions = useGetAllDivisions()
    // The router commits a search change a microtask after navigate, too late
    // for a controlled input, so the typed words live in state and are reset
    // only when the URL words change from elsewhere, such as the Clear link.
    const [typedTitle, setTypedTitle] = useState<string>(title ?? '')
    const [lastUrlTitle, setLastUrlTitle] = useState<string | undefined>(title)
    if (title !== lastUrlTitle) {
      setLastUrlTitle(title)
      setTypedTitle(title ?? '')
    }
    const typedWords = typedTitle.trim()
    const { settledText: debateWords } = useSettledText(
      typedWords,
      DEBATE_SEARCH_DELAY_MS
    )
    const canSearchDebates = typedWords.length >= DEBATE_WORDS_MIN_LENGTH
    const debateSearch = useGetSearchDivisions(
      debateWords.length >= DEBATE_WORDS_MIN_LENGTH
        ? { q: debateWords }
        : undefined
    )
    const isSearchingDebates =
      canSearchDebates && (typedWords !== debateWords || debateSearch.isLoading)
    const legislativeAssemblies = parliaments.data?.legislative_assemblies ?? []
    const searchedLegislativeAssembly = findLegislativeAssemblyByDateRange(
      legislativeAssemblies,
      from,
      to
    )
    const isLoading = parliaments.isLoading || divisions.isLoading
    const isLoadingError =
      parliaments.isLoadingError || divisions.isLoadingError
    const isRefetching = parliaments.isRefetching || divisions.isRefetching

    function retryDivisions() {
      void parliaments.refetch()
      void divisions.refetch()
    }

    function applyFilters(values: FormFilterDivisionsValues) {
      const electionYear = parseLegislativeAssemblyOption(values.parliament)
      const chosenLegislativeAssembly =
        electionYear === undefined
          ? undefined
          : findLegislativeAssembly(legislativeAssemblies, electionYear)
      const isDateRangeKept =
        chosenLegislativeAssembly === undefined &&
        searchedLegislativeAssembly === undefined
      const parliamentValue =
        chosenLegislativeAssembly === undefined
          ? mapFilterToSearchValue(values.parliament)
          : undefined
      setTypedTitle(values.title)
      void navigate({
        to: '/divisions',
        search: {
          title: values.title.trim() === '' ? undefined : values.title,
          parliament:
            parliamentValue === undefined ? undefined : Number(parliamentValue),
          from:
            chosenLegislativeAssembly?.first_sitting_date ??
            (isDateRangeKept ? from : undefined),
          to:
            chosenLegislativeAssembly?.last_sitting_date ??
            (isDateRangeKept ? to : undefined),
          noes: mapFilterToSearchValue(values.noes) as
            DivisionCountFilter | undefined,
        },
        replace: true,
      })
    }

    function getDebateMatchSlugs(): Set<string | null> {
      if (!canSearchDebates || isSearchingDebates) return new Set()
      return new Set(debateSearch.data?.report_slugs)
    }

    function renderDivisions() {
      if (isLoading || !divisions.data) return <SkeletonDivisions />
      const filteredDivisions = divisions.data.filter((division) =>
        isMatchingDivision(division, { parliament, from, to, noes })
      )
      const titleMatches = filteredDivisions.filter((division) =>
        isEveryWordMatched(
          splitIntoWords(typedTitle),
          splitIntoWords(division.report_title ?? '')
        )
      )
      const debateMatchSlugs = getDebateMatchSlugs()
      const debateMatches = filteredDivisions.filter(
        (division) =>
          debateMatchSlugs.has(division.report_slug) &&
          !titleMatches.includes(division)
      )
      const shownCount = titleMatches.length + debateMatches.length
      const hasDebateSearchFailed =
        canSearchDebates && !isSearchingDebates && debateSearch.isError
      return (
        <>
          <div className="space-y-2">
            <div role="status" className="text-muted-foreground text-sm">
              {shownCount > 0 && (
                <p>
                  {formatCount(shownCount, 'recorded vote', 'recorded votes')}
                </p>
              )}
              {isSearchingDebates && <p>Searching the debates</p>}
              {hasDebateSearchFailed && (
                <p>
                  Couldn&apos;t search the debates. Results include title
                  matches only.
                </p>
              )}
              {shownCount === 0 && !isSearchingDebates && (
                <NoticeEmpty
                  icon={Vote}
                  title="No matching votes"
                  description="Try fewer filters or different words."
                />
              )}
            </div>
            {debateMatches.length > 0 &&
              hasPlainWordOutsideQuotes(typedWords) && (
                <TextDivisionWordFormsNote
                  exactWord={getSingleUnquotedWord(typedWords)}
                />
              )}
          </div>
          <ListDivisionMatches
            titleMatches={titleMatches}
            debateMatches={debateMatches}
          />
        </>
      )
    }

    // The filters stay mounted while the list loads, so a reader who starts
    // typing before it arrives keeps the field and what they typed
    function renderBody() {
      if (
        !isLoading &&
        (isLoadingError || !parliaments.data || !divisions.data)
      ) {
        return (
          <NoticeErrorDivisions
            onRetry={retryDivisions}
            isRetrying={isRefetching}
          />
        )
      }
      const loadedDivisions = divisions.data ?? []
      return (
        <div className="space-y-6">
          <FormFilterDivisions
            values={{
              title: typedTitle,
              parliament: getParliamentFilterValue(
                parliament,
                searchedLegislativeAssembly
              ),
              noes: noes ?? FILTER_ALL,
            }}
            parliaments={getParliamentsWithDivisions(
              parliaments.data?.parliaments ?? [],
              loadedDivisions,
              parliament
            )}
            legislativeAssemblies={getLegislativeAssembliesWithDivisions(
              legislativeAssemblies,
              loadedDivisions
            )}
            onChange={applyFilters}
          />
          {renderDivisions()}
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Recorded votes"
          description="Parliament calls these divisions."
          titleAction={<ButtonCopyLink path="/divisions" />}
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
                  <BreadcrumbPage>Recorded votes</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        {renderBody()}
      </div>
    )
  },
})
