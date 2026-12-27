import type { DissentData } from '@/api/dissents/getAllDissents'
import { useGetAllDissents } from '@/api/dissents/getAllDissents'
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
import { ListVoteMatches } from '@/components/divisions/ListVoteMatches'
import { NoticeErrorDivisions } from '@/components/divisions/NoticeErrorDivisions'
import { SkeletonDivisions } from '@/components/divisions/SkeletonDivisions'
import { TableDissents } from '@/components/divisions/TableDissents'
import { TableDivisions } from '@/components/divisions/TableDivisions'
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  FILTER_ALL,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
} from '@/constants/constants'
import {
  COUNTED_VOTES_LABEL,
  DEBATE_SEARCH_DELAY_MS,
  DEBATE_WORDS_MIN_LENGTH,
  DISSENTS_LABEL,
} from '@/constants/divisions/constants'
import {
  DivisionCountFilter,
  RecordedVotesTab,
} from '@/constants/divisions/enums'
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
import { getAddedSpellingsNotice } from '@/lib/spellingNotice'
import {
  formatCount,
  isDateInRange,
  isEveryWordMatched,
  mapFilterToSearchValue,
  splitIntoWords,
} from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { ChevronLeft, Vote } from 'lucide-react'
import { type ReactNode, useState } from 'react'
import { z } from 'zod'

const divisionsSearchSchema = z.object({
  votes: z.enum(RecordedVotesTab).optional().catch(undefined),
  title: z.string().optional(),
  parliament: z.coerce.number().int().min(0).optional(),
  from: z.iso.date().optional().catch(undefined),
  to: z.iso.date().optional().catch(undefined),
  noes: z.enum(DivisionCountFilter).optional().catch(undefined),
})

type RecordedVote = Pick<
  DivisionData,
  'sitting_date' | 'parliament_number' | 'report_slug' | 'report_title'
>

interface VoteFilters {
  parliament: number | undefined
  from: string | undefined
  to: string | undefined
}

function isMatchingCount(
  count: number | null,
  countFilter: DivisionCountFilter | undefined
): boolean {
  if (countFilter === undefined) return true
  const hasCount = count !== null && count > 0
  return countFilter === DivisionCountFilter.WITH ? hasCount : !hasCount
}

function isMatchingVote(vote: RecordedVote, filters: VoteFilters): boolean {
  return (
    (filters.parliament === undefined ||
      vote.parliament_number === filters.parliament) &&
    isDateInRange(vote.sitting_date, filters.from, filters.to)
  )
}

function countDivisions(divisions: DivisionData[]): number {
  return divisions.length
}

// One row can hold several votes
function countDissentVotes(dissents: DissentData[]): number {
  return dissents.reduce(
    (voteCount, dissent) => voteCount + dissent.question_count,
    0
  )
}

function renderDivisionTable(divisions: DivisionData[]) {
  return <TableDivisions divisions={divisions} />
}

function renderDissentTable(dissents: DissentData[]) {
  return <TableDissents dissents={dissents} />
}

// The chosen Parliament stays listed on a tab where it has no votes, so the field still names it
function getParliamentsWithVotes(
  parliaments: ParliamentData[],
  votes: RecordedVote[],
  selectedParliament: number | undefined
): ParliamentData[] {
  const parliamentNumbers = new Set(votes.map((vote) => vote.parliament_number))
  return parliaments
    .filter(
      ({ parliament_number: parliamentNumber }) =>
        parliamentNumber === selectedParliament ||
        (parliamentNumbers.has(parliamentNumber) &&
          parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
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

function getLegislativeAssembliesWithVotes(
  legislativeAssemblies: LegislativeAssemblyData[],
  votes: RecordedVote[],
  selectedLegislativeAssembly: LegislativeAssemblyData | undefined
): LegislativeAssemblyData[] {
  const electionYears = new Set(
    votes.map(
      (vote) =>
        findLegislativeAssemblyByDate(legislativeAssemblies, vote.sitting_date)
          ?.election_year
    )
  )
  return legislativeAssemblies
    .filter(
      (legislativeAssembly) =>
        legislativeAssembly.election_year ===
          selectedLegislativeAssembly?.election_year ||
        electionYears.has(legislativeAssembly.election_year)
    )
    .sort((first, second) => second.election_year - first.election_year)
}

export const Route = createFileRoute('/divisions')({
  validateSearch: divisionsSearchSchema,
  component: function PageDivisions() {
    useDocumentTitle('Recorded votes')
    const { votes: tab, title, parliament, from, to, noes } = Route.useSearch()
    const isDissentsTab = tab === RecordedVotesTab.DISSENTS
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const divisions = useGetAllDivisions()
    const dissents = useGetAllDissents(isDissentsTab)
    const votes = isDissentsTab ? dissents : divisions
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
    const isLoading = parliaments.isLoading || votes.isLoading
    const isLoadingError = parliaments.isLoadingError || votes.isLoadingError
    const isRefetching = parliaments.isRefetching || votes.isRefetching

    function retryVotes() {
      void parliaments.refetch()
      void votes.refetch()
    }

    // Dissents have no Noes, so that filter stays behind
    function changeTab(value: string) {
      void navigate({
        to: '/divisions',
        search:
          value === RecordedVotesTab.DISSENTS
            ? { votes: RecordedVotesTab.DISSENTS, title, parliament, from, to }
            : { title, parliament, from, to },
        replace: true,
      })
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
          votes: tab,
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

    function renderMatches<TVote extends RecordedVote>(
      loadedVotes: TVote[],
      countVotes: (votes: TVote[]) => number,
      renderTable: (votes: TVote[]) => ReactNode
    ) {
      const filteredVotes = loadedVotes.filter((vote) =>
        isMatchingVote(vote, { parliament, from, to })
      )
      const titleMatches = filteredVotes.filter((vote) =>
        isEveryWordMatched(
          splitIntoWords(typedTitle),
          splitIntoWords(vote.report_title ?? '')
        )
      )
      const debateMatchSlugs = getDebateMatchSlugs()
      const debateMatches = filteredVotes.filter(
        (vote) =>
          debateMatchSlugs.has(vote.report_slug) && !titleMatches.includes(vote)
      )
      const shownCount = countVotes(titleMatches) + countVotes(debateMatches)
      const hasDebateSearchFailed =
        canSearchDebates && !isSearchingDebates && debateSearch.isError
      return (
        <>
          <div className="space-y-2">
            <div role="status" className="text-muted-foreground text-sm">
              {shownCount > 0 && (
                <p>{formatCount(shownCount, 'vote', 'votes')}</p>
              )}
              {isSearchingDebates && <p>Searching the debates…</p>}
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
                  addedSpellingsNotice={getAddedSpellingsNotice(
                    typedWords,
                    debateSearch.data?.added_forms ?? []
                  )}
                />
              )}
          </div>
          <ListVoteMatches
            titleMatches={titleMatches}
            debateMatches={debateMatches}
            renderTable={renderTable}
          />
        </>
      )
    }

    function renderVotes() {
      if (isLoading || !votes.data) return <SkeletonDivisions />
      if (isDissentsTab) {
        return renderMatches(
          dissents.data?.dissents ?? [],
          countDissentVotes,
          renderDissentTable
        )
      }
      return renderMatches(
        (divisions.data ?? []).filter((division) =>
          isMatchingCount(division.noes, noes)
        ),
        countDivisions,
        renderDivisionTable
      )
    }

    // The filters stay mounted while the list loads, so a reader who starts
    // typing before it arrives keeps the field and what they typed
    function renderBody() {
      if (!isLoading && (isLoadingError || !parliaments.data || !votes.data)) {
        return (
          <NoticeErrorDivisions
            onRetry={retryVotes}
            isRetrying={isRefetching}
          />
        )
      }
      const loadedVotes: RecordedVote[] =
        (isDissentsTab ? dissents.data?.dissents : divisions.data) ?? []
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
            parliaments={getParliamentsWithVotes(
              parliaments.data?.parliaments ?? [],
              loadedVotes,
              parliament
            )}
            legislativeAssemblies={getLegislativeAssembliesWithVotes(
              legislativeAssemblies,
              loadedVotes,
              searchedLegislativeAssembly
            )}
            tab={tab}
            onChange={applyFilters}
          />
          {renderVotes()}
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Recorded votes"
          description="Counted votes (Parliament calls them divisions) and votes where only dissents or abstentions were recorded."
          titleAction={<ButtonCopyLink path="/divisions" />}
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
                    <Link to="/sittings">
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
                  <BreadcrumbPage>Recorded votes</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        <Tabs
          value={tab ?? FILTER_ALL}
          onValueChange={changeTab}
          className="gap-4"
        >
          <TabsList
            variant="line"
            className="flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
          >
            <TabsTrigger value={FILTER_ALL}>{COUNTED_VOTES_LABEL}</TabsTrigger>
            <TabsTrigger value={RecordedVotesTab.DISSENTS}>
              {DISSENTS_LABEL}
            </TabsTrigger>
          </TabsList>
          <TabsContent value={tab ?? FILTER_ALL}>{renderBody()}</TabsContent>
        </Tabs>
      </div>
    )
  },
})
