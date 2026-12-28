import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type { MembershipData, PersonData } from '@/api/people/getAllPersons'
import { useGetAllPersons } from '@/api/people/getAllPersons'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { ListSubpageLinks } from '@/components/layout/ListSubpageLinks'
import { PageHeader } from '@/components/layout/PageHeader'
import type { FormFilterPersonsValues } from '@/components/people/FormFilterPersons'
import { FormFilterPersons } from '@/components/people/FormFilterPersons'
import { ListPersons } from '@/components/people/ListPersons'
import { NoticeErrorPersons } from '@/components/people/NoticeErrorPersons'
import { SkeletonPersons } from '@/components/people/SkeletonPersons'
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
  LINK_CLASS_NAME,
} from '@/constants/constants'
import { PEOPLE_SUBPAGE_LINKS } from '@/constants/layout/constants'
import {
  CONSTITUENCY_SUFFIX_WORDS,
  MEMBERSHIP_PARLIAMENT_NUMBERS,
  SITTING_MPS_FILTER,
} from '@/constants/people/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { buildWordStartPattern } from '@/lib/highlight'
import {
  formatLegislativeAssemblyOption,
  parseLegislativeAssemblyOption,
} from '@/lib/legislativeAssemblies'
import type { ParliamentFilter } from '@/lib/membershipFilter'
import { isMatchingParliament } from '@/lib/membershipFilter'
import { getPersonNameMatches } from '@/lib/personName'
import {
  isEveryWordMatched,
  mapFilterToSearchValue,
  splitIntoWords,
} from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { z } from 'zod'

const peopleSearchSchema = z.object({
  parliament: z.coerce.number().int().min(0).optional(),
  assembly: z.coerce.number().int().optional().catch(undefined),
  sitting: z.literal('true').optional().catch(undefined),
  party: z.string().optional(),
  constituency: z.string().optional(),
  name: z.string().optional(),
})

function splitIntoConstituencyWords(text: string): string[] {
  return splitIntoWords(text).filter(
    (word) => !CONSTITUENCY_SUFFIX_WORDS.has(word)
  )
}

function isMatchingMembership(
  membership: MembershipData,
  parliament: ParliamentFilter,
  party: string | undefined,
  constituencyWords: string[]
): boolean {
  return (
    isMatchingParliament(membership, parliament) &&
    (party === undefined || membership.party === party) &&
    (constituencyWords.length === 0 ||
      membership.constituencies.some((constituency) =>
        isEveryWordMatched(constituencyWords, splitIntoWords(constituency))
      ))
  )
}

function filterPersonsByMembershipAndName(
  persons: PersonData[],
  parliament: ParliamentFilter,
  party: string | undefined,
  typedName: string,
  constituencyWords: string[]
): PersonData[] {
  const personsByName =
    typedName.trim() === ''
      ? persons
      : getPersonNameMatches(typedName, persons).map(({ person }) => person)
  return personsByName.filter((person) =>
    person.memberships.some((membership) =>
      isMatchingMembership(membership, parliament, party, constituencyWords)
    )
  )
}

function getPartiesInParliament(
  persons: PersonData[],
  parliament: ParliamentFilter,
  party: string | undefined
): string[] {
  const parties = new Set(
    persons.flatMap((person) =>
      person.memberships
        .filter((membership) =>
          isMatchingMembership(membership, parliament, undefined, [])
        )
        .map((membership) => membership.party)
    )
  )
  if (party !== undefined) parties.add(party)
  return [...parties].sort()
}

function getParliamentNumbersWithParty(
  persons: PersonData[],
  parliament: ParliamentFilter,
  party: string | undefined
): number[] {
  const memberships = persons.flatMap((person) => person.memberships)
  return MEMBERSHIP_PARLIAMENT_NUMBERS.filter(
    (parliamentNumber) =>
      parliamentNumber === parliament ||
      (parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER &&
        memberships.some((membership) =>
          isMatchingMembership(membership, parliamentNumber, party, [])
        ))
  ).sort((first, second) => second - first)
}

function isSelectedAssembly(
  parliament: ParliamentFilter,
  legislativeAssembly: LegislativeAssemblyData
): boolean {
  return (
    typeof parliament === 'object' &&
    parliament.electionYear === legislativeAssembly.election_year
  )
}

function getLegislativeAssembliesWithParty(
  legislativeAssemblies: LegislativeAssemblyData[],
  persons: PersonData[],
  parliament: ParliamentFilter,
  party: string | undefined
): LegislativeAssemblyData[] {
  const memberships = persons.flatMap((person) => person.memberships)
  return legislativeAssemblies
    .filter(
      (legislativeAssembly) =>
        isSelectedAssembly(parliament, legislativeAssembly) ||
        memberships.some((membership) =>
          isMatchingMembership(
            membership,
            { electionYear: legislativeAssembly.election_year },
            party,
            []
          )
        )
    )
    .sort((first, second) => second.election_year - first.election_year)
}

function getParliamentFilterValue(parliament: ParliamentFilter): string {
  if (parliament === undefined) return FILTER_ALL
  if (typeof parliament === 'object')
    return formatLegislativeAssemblyOption(parliament.electionYear)
  return String(parliament)
}

function getSearchedParliamentFilter(
  sitting: 'true' | undefined,
  assembly: number | undefined,
  parliament: number | undefined
): ParliamentFilter {
  if (sitting !== undefined) return SITTING_MPS_FILTER
  if (assembly !== undefined) return { electionYear: assembly }
  return parliament
}

export const Route = createFileRoute('/people/')({
  validateSearch: peopleSearchSchema,
  component: function PagePeople() {
    useDocumentTitle('People: find Singapore MP speeches')
    const { parliament, assembly, sitting, party, constituency, name } =
      Route.useSearch()
    const parliamentFilter = getSearchedParliamentFilter(
      sitting,
      assembly,
      parliament
    )
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const persons = useGetAllPersons({})
    // The router commits a search change a microtask after navigate, too late
    // for a controlled input, so the typed words live in state and are reset
    // only when the URL words change from elsewhere, such as the Clear link.
    const [typedName, setTypedName] = useState<string>(name ?? '')
    const [lastUrlName, setLastUrlName] = useState<string | undefined>(name)
    const [typedConstituency, setTypedConstituency] = useState<string>(
      constituency ?? ''
    )
    const [lastUrlConstituency, setLastUrlConstituency] = useState<
      string | undefined
    >(constituency)
    if (name !== lastUrlName) {
      setLastUrlName(name)
      setTypedName(name ?? '')
    }
    if (constituency !== lastUrlConstituency) {
      setLastUrlConstituency(constituency)
      setTypedConstituency(constituency ?? '')
    }
    const nameWords = splitIntoWords(typedName)
    const constituencyWords = splitIntoConstituencyWords(typedConstituency)
    const isLoading = parliaments.isLoading || persons.isLoading
    const isLoadingError = parliaments.isLoadingError || persons.isLoadingError
    const isRefetching = parliaments.isRefetching || persons.isRefetching

    function retryPeople() {
      void parliaments.refetch()
      void persons.refetch()
    }

    function applyFilters(values: FormFilterPersonsValues) {
      const isSittingPicked = values.parliament === SITTING_MPS_FILTER
      const assemblyValue = parseLegislativeAssemblyOption(values.parliament)
      const parliamentValue =
        isSittingPicked || assemblyValue !== undefined
          ? undefined
          : mapFilterToSearchValue(values.parliament)
      setTypedName(values.name)
      setTypedConstituency(values.constituency)
      void navigate({
        to: '/people',
        search: {
          parliament:
            parliamentValue === undefined ? undefined : Number(parliamentValue),
          assembly: assemblyValue,
          sitting: isSittingPicked ? 'true' : undefined,
          party: mapFilterToSearchValue(values.party),
          constituency: mapFilterToSearchValue(values.constituency),
          name: mapFilterToSearchValue(values.name),
        },
        replace: true,
      })
    }

    function renderPersons() {
      if (isLoading || !persons.data) return <SkeletonPersons />
      return (
        <>
          {parliamentFilter !== undefined && constituencyWords.length > 0 && (
            <p className="text-sm">
              <Link
                to="/people"
                search={{ party, constituency, name }}
                className={LINK_CLASS_NAME}
              >
                Show all Parliaments
              </Link>
            </p>
          )}
          <ListPersons
            parliaments={parliaments.data?.parliaments ?? []}
            legislativeAssemblies={
              parliaments.data?.legislative_assemblies ?? []
            }
            persons={filterPersonsByMembershipAndName(
              persons.data.persons,
              parliamentFilter,
              party,
              typedName,
              constituencyWords
            )}
            typedName={typedName}
            namePattern={buildWordStartPattern(nameWords)}
            constituencyPattern={buildWordStartPattern(constituencyWords)}
          />
        </>
      )
    }

    // The filters stay mounted while the list loads, so a reader who starts
    // typing before it arrives keeps the field and what they typed
    function renderBody() {
      if (
        !isLoading &&
        (isLoadingError || !parliaments.data || !persons.data)
      ) {
        return (
          <NoticeErrorPersons onRetry={retryPeople} isRetrying={isRefetching} />
        )
      }
      const loadedPersons = persons.data?.persons ?? []
      return (
        <div className="space-y-6">
          <FormFilterPersons
            values={{
              parliament: getParliamentFilterValue(parliamentFilter),
              party: party ?? FILTER_ALL,
              constituency: typedConstituency,
              name: typedName,
            }}
            parliaments={parliaments.data?.parliaments ?? []}
            legislativeAssemblies={getLegislativeAssembliesWithParty(
              parliaments.data?.legislative_assemblies ?? [],
              loadedPersons,
              parliamentFilter,
              party
            )}
            parliamentNumbers={getParliamentNumbersWithParty(
              loadedPersons,
              parliamentFilter,
              party
            )}
            parties={getPartiesInParliament(
              loadedPersons,
              parliamentFilter,
              party
            )}
            onChange={applyFilters}
          />
          {renderPersons()}
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="People"
          titleAction={<ButtonCopyLink path="/people" />}
          belowDescription={<ListSubpageLinks links={PEOPLE_SUBPAGE_LINKS} />}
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
                  <BreadcrumbPage>People</BreadcrumbPage>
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
