import { useGetMinistry } from '@/api/offices/getMinistry'
import { useGetMinistryReports } from '@/api/offices/getMinistryReports'
import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { ButtonCopyFeedLink } from '@/components/layout/ButtonCopyFeedLink'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { PageHeader } from '@/components/layout/PageHeader'
import { BreadcrumbMinistry } from '@/components/ministries/BreadcrumbMinistry'
import { ChartMinistry } from '@/components/ministries/ChartMinistry'
import { ListMinistryReports } from '@/components/ministries/ListMinistryReports'
import { ListMinistrySeeAlso } from '@/components/ministries/ListMinistrySeeAlso'
import { NoticeErrorMinistry } from '@/components/ministries/NoticeErrorMinistry'
import { NoticeErrorMinistryReports } from '@/components/ministries/NoticeErrorMinistryReports'
import { NoticeNotFoundMinistry } from '@/components/ministries/NoticeNotFoundMinistry'
import { SkeletonMinistry } from '@/components/ministries/SkeletonMinistry'
import { SkeletonReportsBySitting } from '@/components/reports/SkeletonReportsBySitting'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import {
  FORMER_LABEL,
  MINISTRY_QUESTIONS_HEADING,
  MINISTRY_SEARCH_LINK_TEXT,
  MINISTRY_TITLE_SUFFIX,
} from '@/constants/ministries/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useFeedLink } from '@/hooks/useFeedLink'
import {
  buildMinistryFeedPath,
  formatCount,
  isMinistryNotFoundError,
} from '@/lib/utils'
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
    const questions = useGetMinistryReports(
      ministry.data?.is_ministry_with_questions
        ? { ministrySlug: ministry.data.slug }
        : undefined
    )
    const canonicalSlug = ministry.data?.slug
    const feedPath =
      ministry.data?.is_ministry_with_questions && !ministry.data.is_former
        ? buildMinistryFeedPath(ministry.data.slug)
        : undefined
    useDocumentTitle(
      ministry.data && `${ministry.data.name}, ${MINISTRY_TITLE_SUFFIX}`
    )
    useFeedLink(feedPath, ministry.data && `Questions to ${ministry.data.name}`)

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

    function retryQuestions() {
      void questions.refetch()
    }

    function loadMoreQuestions() {
      void questions.fetchNextPage()
    }

    function renderQuestions(ministryName: string) {
      if (questions.isLoading) {
        return (
          <>
            <Skeleton className="h-5 w-24" />
            <SkeletonReportsBySitting />
          </>
        )
      }
      if (questions.isLoadingError || !questions.data) {
        return (
          <NoticeErrorMinistryReports
            onRetry={retryQuestions}
            isRetrying={questions.isRefetching}
          />
        )
      }
      const [firstPage] = questions.data.pages
      return (
        <>
          {firstPage.total_count > 0 && (
            <p className="text-muted-foreground text-sm">
              {formatCount(firstPage.total_count, 'question', 'questions')}
            </p>
          )}
          <ListMinistryReports
            reports={questions.data.pages.flatMap((page) => page.reports)}
            ministryName={ministryName}
            hasNextPage={questions.hasNextPage}
            isFetchingNextPage={questions.isFetchingNextPage}
            isFetchNextPageError={questions.isFetchNextPageError}
            onLoadMore={loadMoreQuestions}
          />
        </>
      )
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
          titleAction={
            <>
              <ButtonCopyLink path={`/ministries/${data.slug}`} />
              {feedPath !== undefined && (
                <ButtonCopyFeedLink feedPath={feedPath} />
              )}
            </>
          }
          badge={
            data.is_former && <Badge variant="tag-quiet">{FORMER_LABEL}</Badge>
          }
          breadcrumb={<BreadcrumbMinistry name={data.name} />}
        />
        <ChartMinistry
          ministry={data}
          parliaments={parliaments.data.parliaments}
          legislativeAssemblies={parliaments.data.legislative_assemblies}
          markedPersonId={person}
        />
        {data.see_also.length > 0 && (
          <ListMinistrySeeAlso seeAlsos={data.see_also} />
        )}
        <div className="border-separator border-t pt-4">
          <TextReportProblem title={data.name} />
        </div>
        {data.is_ministry_with_questions && (
          <section aria-labelledby="questions" className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <HeadingSection
                id="questions"
                name={MINISTRY_QUESTIONS_HEADING}
                headingClassName="font-serif text-xl lg:text-2xl"
              />
              <Button asChild variant="link" size="sm">
                <Link to="/search" search={{ ministry: data.slug }}>
                  {MINISTRY_SEARCH_LINK_TEXT}
                </Link>
              </Button>
            </div>
            {renderQuestions(data.name)}
          </section>
        )}
      </div>
    )
  },
})
