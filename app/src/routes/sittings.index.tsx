import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetAllSittingsByYear } from '@/api/sittings/getAllSittingsByYear'
import { ButtonCopyFeedLink } from '@/components/layout/ButtonCopyFeedLink'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { ListSubpageLinks } from '@/components/layout/ListSubpageLinks'
import { PageHeader } from '@/components/layout/PageHeader'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { FormYearBar } from '@/components/sittings/FormYearBar'
import { ListSittingsByYear } from '@/components/sittings/ListSittingsByYear'
import { ListYearColumn } from '@/components/sittings/ListYearColumn'
import { NoticeErrorSittings } from '@/components/sittings/NoticeErrorSittings'
import { SkeletonSittingsByYear } from '@/components/sittings/SkeletonSittingsByYear'
import { SkeletonYearBar } from '@/components/sittings/SkeletonYearBar'
import { SkeletonYearColumn } from '@/components/sittings/SkeletonYearColumn'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { SITTINGS_SUBPAGE_LINKS } from '@/constants/layout/constants'
import { SITTINGS_FEED_PATH } from '@/constants/sittings/constants'
import { useActiveYear } from '@/hooks/useActiveYear'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useFeedLink } from '@/hooks/useFeedLink'
import { useHasScrolledUp } from '@/hooks/useHasScrolledUp'
import { useKeepYearInPlace } from '@/hooks/useKeepYearInPlace'
import type { YearLink } from '@/lib/sittingsByYear'
import {
  getParliamentYearLinks,
  getSittingYearsNewestFirst,
  pickLegislativeAssemblyYearLink,
  pickParliamentYearLink,
  pickStartYear,
  sortSittingsNewestFirst,
} from '@/lib/sittingsByYear'
import { groupSittingsByYear } from '@/lib/sittingYears'
import {
  createFileRoute,
  Link,
  useLocation,
  useNavigate,
} from '@tanstack/react-router'
import type { MouseEvent } from 'react'
import { useEffect, useMemo } from 'react'
import { z } from 'zod'

const sittingsSearchSchema = z.object({
  year: z.coerce.number().int().min(0).optional(),
  parliament: z.coerce.number().int().min(0).optional(),
  assembly: z.coerce.number().int().optional().catch(undefined),
})

export const Route = createFileRoute('/sittings/')({
  validateSearch: sittingsSearchSchema,
  component: function PageSittings() {
    useDocumentTitle('Singapore Parliament sittings')
    useFeedLink(SITTINGS_FEED_PATH, 'Sittings')
    const { year, parliament, assembly } = Route.useSearch()
    const navigate = useNavigate()
    const hash = useLocation({ select: (location) => location.hash })
    const parliaments = useGetAllParliaments()
    const legislativeAssemblies = useMemo(
      () => parliaments.data?.legislative_assemblies ?? [],
      [parliaments.data]
    )
    const parliamentYearLinks = useMemo(
      () =>
        getParliamentYearLinks(
          parliaments.data?.parliaments ?? [],
          legislativeAssemblies
        ),
      [parliaments.data, legislativeAssemblies]
    )
    const years = useMemo(
      () => getSittingYearsNewestFirst(parliamentYearLinks),
      [parliamentYearLinks]
    )
    const startYear =
      parliament === undefined && assembly === undefined
        ? pickStartYear(year, hash, years)
        : undefined
    const sittings = useGetAllSittingsByYear(
      startYear === undefined
        ? undefined
        : {
            year: startYear,
            newest_year: years[0],
            oldest_year: years[years.length - 1],
          }
    )
    const { hasScrolledUp } = useHasScrolledUp(
      sittings.data === undefined ? undefined : startYear
    )
    // A page fetch in one direction cancels one running in the other, so each
    // direction waits for the other to finish.
    const canLoadNewerYear =
      sittings.hasPreviousPage && hasScrolledUp && !sittings.isFetchingNextPage
    const loadedSittings = useMemo(
      () =>
        sortSittingsNewestFirst(
          sittings.data?.pages.flatMap((page) => page.sittings) ?? []
        ),
      [sittings.data]
    )
    const sittingYears = useMemo(
      () => groupSittingsByYear(loadedSittings),
      [loadedSittings]
    )
    const loadedYears = useMemo(
      () => sittingYears.map((sittingYear) => sittingYear.year),
      [sittingYears]
    )
    useKeepYearInPlace({
      newestYear: loadedYears[0],
      canLoadNewerYear,
      isLoadingNewerYear: sittings.isFetchingPreviousPage,
      isLoadNewerYearError: sittings.isFetchPreviousPageError,
    })
    const { activeYear } = useActiveYear(loadedYears, hash)

    useEffect(
      function redirectParliamentLinkToYear() {
        if (!parliaments.data) return
        let yearLink: YearLink | undefined
        if (assembly !== undefined) {
          yearLink = pickLegislativeAssemblyYearLink(
            parliamentYearLinks,
            assembly,
            hash
          )
        } else if (parliament !== undefined) {
          yearLink = pickParliamentYearLink(
            parliamentYearLinks,
            parliament,
            hash
          )
        } else {
          return
        }
        void navigate({
          to: '/sittings',
          search: yearLink === undefined ? {} : { year: yearLink.year },
          hash: yearLink?.hash,
          replace: true,
        })
      },
      [
        parliament,
        assembly,
        parliaments.data,
        parliamentYearLinks,
        hash,
        navigate,
      ]
    )

    function retryParliaments() {
      void parliaments.refetch()
    }

    function retrySittings() {
      void sittings.refetch()
    }

    function loadNewerSittings() {
      void sittings.fetchPreviousPage()
    }

    function loadOlderSittings() {
      void sittings.fetchNextPage()
    }

    function jumpToYear(event: MouseEvent<HTMLAnchorElement>) {
      const target = document.getElementById(event.currentTarget.hash.slice(1))
      if (event.currentTarget.href === window.location.href) {
        event.preventDefault()
        target?.scrollIntoView()
      }
      target?.focus({ preventScroll: true })
    }

    function chooseYear(chosenYear: number) {
      const yearHash = String(chosenYear)
      void navigate({
        to: '/sittings',
        search: { year: chosenYear },
        hash: yearHash,
      }).then(() => document.getElementById(yearHash)?.scrollIntoView())
    }

    function renderSittings() {
      if (sittings.isLoadingError) {
        return (
          <NoticeErrorSittings
            onRetry={retrySittings}
            isRetrying={sittings.isRefetching}
          />
        )
      }
      if (!sittings.data) return <SkeletonSittingsByYear />
      return (
        <div className="space-y-8">
          <PaginationInfiniteScroll
            hasNextPage={canLoadNewerYear}
            isFetchingNextPage={sittings.isFetchingPreviousPage}
            isFetchNextPageError={sittings.isFetchPreviousPageError}
            onLoadMore={loadNewerSittings}
            loadingRows={<SkeletonSittingsByYear />}
            shownCount={loadedSittings.length}
          />
          <ListSittingsByYear
            sittingYears={sittingYears}
            legislativeAssemblies={legislativeAssemblies}
          />
          <PaginationInfiniteScroll
            hasNextPage={
              sittings.hasNextPage && !sittings.isFetchingPreviousPage
            }
            isFetchingNextPage={sittings.isFetchingNextPage}
            isFetchNextPageError={sittings.isFetchNextPageError}
            onLoadMore={loadOlderSittings}
            loadingRows={<SkeletonSittingsByYear />}
            shownCount={loadedSittings.length}
          />
        </div>
      )
    }

    function renderBody() {
      if (parliaments.isLoadingError) {
        return (
          <NoticeErrorSittings
            onRetry={retryParliaments}
            isRetrying={parliaments.isRefetching}
          />
        )
      }
      return (
        <>
          {parliaments.data ? (
            <FormYearBar
              years={years}
              activeYear={activeYear}
              onChooseYear={chooseYear}
            />
          ) : (
            <SkeletonYearBar />
          )}
          <div className="md:grid md:grid-cols-[14.5rem_minmax(0,1fr)] md:items-start md:gap-x-12">
            {parliaments.data ? (
              <ListYearColumn
                years={years}
                activeYear={activeYear}
                onJumpToYear={jumpToYear}
              />
            ) : (
              <SkeletonYearColumn />
            )}
            <div className="max-w-[70ch]">{renderSittings()}</div>
          </div>
        </>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Sittings"
          description="Days Parliament and the Legislative Assembly met."
          belowDescription={<ListSubpageLinks links={SITTINGS_SUBPAGE_LINKS} />}
          titleAction={
            <>
              <ButtonCopyLink path="/sittings" />
              <ButtonCopyFeedLink feedPath={SITTINGS_FEED_PATH} />
            </>
          }
          hasRule="phone"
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
                  <BreadcrumbPage>Sittings</BreadcrumbPage>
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
