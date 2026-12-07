import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetAllDivisions } from '@/api/divisions/getAllDivisions'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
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
import { FILTER_ALL } from '@/constants/constants'
import { DivisionCountFilter } from '@/constants/divisions/enums'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  formatCount,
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
  type: z.enum(ReportType).optional().catch(undefined),
  noes: z.enum(DivisionCountFilter).optional().catch(undefined),
  abstentions: z.enum(DivisionCountFilter).optional().catch(undefined),
})

interface DivisionFilters {
  titleWords: string[]
  parliament: number | undefined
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
    (filters.type === undefined || division.report_type === filters.type) &&
    isMatchingCount(division.noes, filters.noes) &&
    isMatchingCount(division.abstentions, filters.abstentions)
  )
}

function getParliamentsWithDivisions(
  parliaments: ParliamentData[],
  divisions: DivisionData[]
): ParliamentData[] {
  const parliamentNumbers = new Set(
    divisions.map((division) => division.parliament_number)
  )
  return parliaments
    .filter((parliament) => parliamentNumbers.has(parliament.parliament_number))
    .sort((first, second) => second.parliament_number - first.parliament_number)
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
    useDocumentTitle('Divisions')
    const { title, parliament, type, noes, abstentions } = Route.useSearch()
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
    const isLoading = parliaments.isLoading || divisions.isLoading
    const isLoadingError =
      parliaments.isLoadingError || divisions.isLoadingError
    const isRefetching = parliaments.isRefetching || divisions.isRefetching

    function retryDivisions() {
      void parliaments.refetch()
      void divisions.refetch()
    }

    function applyFilters(values: FormFilterDivisionsValues) {
      const parliamentValue = mapFilterToSearchValue(values.parliament)
      setTypedTitle(values.title)
      void navigate({
        to: '/divisions',
        search: {
          title: values.title.trim() === '' ? undefined : values.title,
          parliament:
            parliamentValue === undefined ? undefined : Number(parliamentValue),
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
                title="No divisions match these filters"
                description="Try fewer filters or a different spelling."
              />
            ) : (
              <p className="text-muted-foreground text-sm">
                {formatCount(shownDivisions.length, 'division', 'divisions')}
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
              parliament:
                parliament === undefined ? FILTER_ALL : String(parliament),
              type: type ?? FILTER_ALL,
              noes: noes ?? FILTER_ALL,
              abstentions: abstentions ?? FILTER_ALL,
            }}
            parliaments={getParliamentsWithDivisions(
              parliaments.data?.parliaments ?? [],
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
          title="Divisions"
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
                  <BreadcrumbPage>Divisions</BreadcrumbPage>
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
