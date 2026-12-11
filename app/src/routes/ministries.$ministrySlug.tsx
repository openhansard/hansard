import { useGetMinistry } from '@/api/offices/getMinistry'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { BreadcrumbMinistry } from '@/components/ministries/BreadcrumbMinistry'
import { ChartMinistry } from '@/components/ministries/ChartMinistry'
import { ListMinistrySeeAlso } from '@/components/ministries/ListMinistrySeeAlso'
import { NoticeErrorMinistry } from '@/components/ministries/NoticeErrorMinistry'
import { NoticeNotFoundMinistry } from '@/components/ministries/NoticeNotFoundMinistry'
import { SkeletonMinistry } from '@/components/ministries/SkeletonMinistry'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  FORMER_LABEL,
  MINISTRY_SEARCH_LINK_TEXT,
  MINISTRY_TITLE_SUFFIX,
} from '@/constants/ministries/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { isMinistryNotFoundError } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useEffect } from 'react'
import { z } from 'zod'

const ministrySearchSchema = z.object({
  person: z.coerce.number().int().min(1).optional().catch(undefined),
})

export const Route = createFileRoute('/ministries/$ministrySlug')({
  validateSearch: ministrySearchSchema,
  component: function PageMinistry() {
    const { ministrySlug } = Route.useParams()
    const { person } = Route.useSearch()
    const navigate = useNavigate()
    const ministry = useGetMinistry({ ministrySlug })
    const parliaments = useGetAllParliaments()
    const canonicalSlug = ministry.data?.slug
    useDocumentTitle(
      ministry.data && `${ministry.data.name}, ${MINISTRY_TITLE_SUFFIX}`
    )

    useEffect(
      function redirectToCanonicalSlug() {
        if (canonicalSlug === undefined || canonicalSlug === ministrySlug) {
          return
        }
        void navigate({
          to: '/ministries/$ministrySlug',
          params: { ministrySlug: canonicalSlug },
          replace: true,
        })
      },
      [canonicalSlug, ministrySlug, navigate]
    )

    function retryMinistry() {
      if (ministry.isLoadingError) void ministry.refetch()
      if (parliaments.isLoadingError) void parliaments.refetch()
    }

    if (ministry.isLoadingError && isMinistryNotFoundError(ministry.error)) {
      return <NoticeNotFoundMinistry />
    }
    if (ministry.isLoading || parliaments.isLoading) return <SkeletonMinistry />
    if (
      ministry.isLoadingError ||
      parliaments.isLoadingError ||
      !ministry.data ||
      !parliaments.data
    ) {
      return (
        <NoticeErrorMinistry
          onRetry={retryMinistry}
          isRetrying={ministry.isRefetching || parliaments.isRefetching}
        />
      )
    }

    const { data } = ministry

    return (
      <div className="space-y-8">
        <PageHeader
          title={data.name}
          titleAction={<ButtonCopyLink path={`/ministries/${data.slug}`} />}
          badge={
            data.is_former && <Badge variant="tag-quiet">{FORMER_LABEL}</Badge>
          }
          breadcrumb={<BreadcrumbMinistry name={data.name} />}
        />
        <div className="space-y-4">
          {data.is_ministry_with_questions && (
            <div className="flex flex-wrap items-center justify-end gap-x-4 gap-y-2">
              <Button asChild variant="link" size="sm">
                <Link to="/search" search={{ ministry: data.slug }}>
                  {MINISTRY_SEARCH_LINK_TEXT}
                </Link>
              </Button>
            </div>
          )}
          <ChartMinistry
            ministry={data}
            parliaments={parliaments.data.parliaments}
            legislativeAssemblies={parliaments.data.legislative_assemblies}
            markedPersonId={person}
          />
        </div>
        {data.see_also.length > 0 && (
          <ListMinistrySeeAlso seeAlsos={data.see_also} />
        )}
        <div className="border-separator border-t pt-4">
          <TextReportProblem title={data.name} />
        </div>
      </div>
    )
  },
})
