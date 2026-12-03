import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetAllDivisions } from '@/api/divisions/getAllDivisions'
import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type { FormFilterDivisionsValues } from '@/components/divisions/FormFilterDivisions'
import { FormFilterDivisions } from '@/components/divisions/FormFilterDivisions'
import { ListDivisionsByParliament } from '@/components/divisions/ListDivisionsByParliament'
import { NoticeErrorDivisions } from '@/components/divisions/NoticeErrorDivisions'
import { SkeletonDivisions } from '@/components/divisions/SkeletonDivisions'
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
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatCount, mapFilterToSearchValue } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { Vote } from 'lucide-react'
import { z } from 'zod'

const divisionsSearchSchema = z.object({
  parliament: z.coerce.number().int().min(0).optional(),
  noes: z.enum(DivisionCountFilter).optional().catch(undefined),
  abstentions: z.enum(DivisionCountFilter).optional().catch(undefined),
})

function isMatchingCount(
  count: number | null,
  countFilter: DivisionCountFilter | undefined
): boolean {
  if (countFilter === undefined) return true
  const hasCount = count !== null && count > 0
  return countFilter === DivisionCountFilter.WITH ? hasCount : !hasCount
}

function filterDivisions(
  divisions: DivisionData[],
  parliament: number | undefined,
  noes: DivisionCountFilter | undefined,
  abstentions: DivisionCountFilter | undefined
): DivisionData[] {
  return divisions.filter(
    (division) =>
      (parliament === undefined || division.parliament_number === parliament) &&
      isMatchingCount(division.noes, noes) &&
      isMatchingCount(division.abstentions, abstentions)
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

export const Route = createFileRoute('/divisions')({
  validateSearch: divisionsSearchSchema,
  component: function PageDivisions() {
    useDocumentTitle('Divisions')
    const { parliament, noes, abstentions } = Route.useSearch()
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const divisions = useGetAllDivisions()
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
      void navigate({
        to: '/divisions',
        search: {
          parliament:
            parliamentValue === undefined ? undefined : Number(parliamentValue),
          noes: mapFilterToSearchValue(values.noes) as
            DivisionCountFilter | undefined,
          abstentions: mapFilterToSearchValue(values.abstentions) as
            DivisionCountFilter | undefined,
        },
        replace: true,
      })
    }

    function renderBody() {
      if (isLoading) return <SkeletonDivisions />
      if (isLoadingError || !parliaments.data || !divisions.data) {
        return (
          <NoticeErrorDivisions
            onRetry={retryDivisions}
            isRetrying={isRefetching}
          />
        )
      }
      const shownDivisions = filterDivisions(
        divisions.data,
        parliament,
        noes,
        abstentions
      )
      return (
        <div className="space-y-6">
          <FormFilterDivisions
            values={{
              parliament:
                parliament === undefined ? FILTER_ALL : String(parliament),
              noes: noes ?? FILTER_ALL,
              abstentions: abstentions ?? FILTER_ALL,
            }}
            parliaments={getParliamentsWithDivisions(
              parliaments.data.parliaments,
              divisions.data
            )}
            onChange={applyFilters}
          />
          <ListDivisionsByParliament divisions={shownDivisions} />
          <div role="status">
            {shownDivisions.length === 0 ? (
              <NoticeEmpty
                icon={Vote}
                title="No divisions match these filters"
                description="Try fewer filters."
              />
            ) : (
              <p className="text-muted-foreground text-sm">
                {formatCount(shownDivisions.length, 'division', 'divisions')}
              </p>
            )}
          </div>
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Divisions"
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
