import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetAllDivisions } from '@/api/divisions/getAllDivisions'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type { FormFilterDivisionsValues } from '@/components/divisions/FormFilterDivisions'
import { FormFilterDivisions } from '@/components/divisions/FormFilterDivisions'
import { ListDivisionsByParliament } from '@/components/divisions/ListDivisionsByParliament'
import { NoticeErrorDivisions } from '@/components/divisions/NoticeErrorDivisions'
import { SkeletonDivisions } from '@/components/divisions/SkeletonDivisions'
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
import { DivisionCountFilter } from '@/constants/divisions/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  findLegislativeAssembly,
  findLegislativeAssemblyByDate,
  findLegislativeAssemblyByDateRange,
  formatLegislativeAssemblyOption,
  parseLegislativeAssemblyOption,
} from '@/lib/legislativeAssemblies'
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
  type: z.enum(ReportType).optional().catch(undefined),
  noes: z.enum(DivisionCountFilter).optional().catch(undefined),
  abstentions: z.enum(DivisionCountFilter).optional().catch(undefined),
})

interface DivisionFilters {
  titleWords: string[]
  parliament: number | undefined
  from: string | undefined
  to: string | undefined
  type: ReportType | undefined
  noes: DivisionCountFilter | undefined
  abstentions: DivisionCountFilter | undefined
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
    isEveryWordMatched(
      filters.titleWords,
      splitIntoWords(division.report_title ?? '')
    ) &&
    (filters.parliament === undefined ||
      division.parliament_number === filters.parliament) &&
    isDateInRange(division.sitting_date, filters.from, filters.to) &&
    (filters.type === undefined || division.report_type === filters.type) &&
    isMatchingCount(division.noes, filters.noes) &&
    isMatchingCount(division.abstentions, filters.abstentions)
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

function getReportTypesWithDivisions(divisions: DivisionData[]): ReportType[] {
  const reportTypes = new Set(divisions.map((division) => division.report_type))
  return (Object.keys(REPORT_TYPE_LABELS) as ReportType[]).filter(
    (reportType) => reportTypes.has(reportType)
  )
}

export const Route = createFileRoute('/divisions')({
  validateSearch: divisionsSearchSchema,
  component: function PageDivisions() {
    useDocumentTitle('Recorded votes')
    const { title, parliament, from, to, type, noes, abstentions } =
      Route.useSearch()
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
          type: mapFilterToSearchValue(values.type) as ReportType | undefined,
          noes: mapFilterToSearchValue(values.noes) as
            DivisionCountFilter | undefined,
          abstentions: mapFilterToSearchValue(values.abstentions) as
            DivisionCountFilter | undefined,
        },
        replace: true,
      })
    }

    function renderDivisions() {
      if (isLoading || !divisions.data) return <SkeletonDivisions />
      const filters: DivisionFilters = {
        titleWords: splitIntoWords(typedTitle),
        parliament,
        from,
        to,
        type,
        noes,
        abstentions,
      }
      const shownDivisions = divisions.data.filter((division) =>
        isMatchingDivision(division, filters)
      )
      return (
        <>
          <ListDivisionsByParliament divisions={shownDivisions} />
          <div role="status">
            {shownDivisions.length === 0 ? (
              <NoticeEmpty
                icon={Vote}
                title="No votes match these filters"
                description="Try fewer filters or a different spelling."
              />
            ) : (
              <p className="text-muted-foreground text-sm">
                {formatCount(
                  shownDivisions.length,
                  'recorded vote',
                  'recorded votes'
                )}
              </p>
            )}
          </div>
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
              type: type ?? FILTER_ALL,
              noes: noes ?? FILTER_ALL,
              abstentions: abstentions ?? FILTER_ALL,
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
            reportTypes={getReportTypesWithDivisions(loadedDivisions)}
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
