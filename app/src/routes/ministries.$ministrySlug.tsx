import { useGetMinistry } from '@/api/offices/getMinistry'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { ChartMinistry } from '@/components/ministries/ChartMinistry'
import { ListMinistrySeeAlso } from '@/components/ministries/ListMinistrySeeAlso'
import { NoticeErrorMinistry } from '@/components/ministries/NoticeErrorMinistry'
import { NoticeNotFoundMinistry } from '@/components/ministries/NoticeNotFoundMinistry'
import { SkeletonMinistry } from '@/components/ministries/SkeletonMinistry'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import {
  FORMER_LABEL,
  MINISTRIES_TITLE,
  MINISTRY_TITLE_SUFFIX,
} from '@/constants/ministries/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { isMinistryNotFoundError } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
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
                    <Link to="/ministries">
                      <ChevronLeft
                        aria-hidden="true"
                        className="size-4 sm:hidden"
                      />
                      {MINISTRIES_TITLE}
                    </Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="max-sm:hidden" />
                <BreadcrumbItem className="max-sm:hidden">
                  <BreadcrumbPage>{data.name}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        <ChartMinistry
          ministry={data}
          parliaments={parliaments.data.parliaments}
          markedPersonId={person}
        />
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
