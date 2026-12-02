import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import { PageHeader } from '@/components/layout/PageHeader'
import { ListMinistryEntries } from '@/components/ministries/ListMinistryEntries'
import { ListMinistryNotes } from '@/components/ministries/ListMinistryNotes'
import { NoticeErrorMinistries } from '@/components/ministries/NoticeErrorMinistries'
import { SkeletonMinistries } from '@/components/ministries/SkeletonMinistries'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { NUMBER_LOCALE } from '@/constants/constants'
import {
  FORMER_MINISTRIES_HEADING,
  FORMER_OFFICES_HEADING,
  MINISTRIES_FOLD_SUMMARY,
  MINISTRIES_HEADING,
  MINISTRIES_TITLE,
  OFFICES_HEADING,
  PORTFOLIOS_HEADING,
} from '@/constants/ministries/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { getMinistryFootnotes } from '@/lib/ministries'
import { createFileRoute, Link } from '@tanstack/react-router'
import { ChevronDown } from 'lucide-react'

export const Route = createFileRoute('/ministries/')({
  component: function PageMinistries() {
    useDocumentTitle(MINISTRIES_TITLE)
    const ministries = useGetAllMinistries({})

    function retryMinistries() {
      void ministries.refetch()
    }

    function renderBody() {
      if (ministries.isLoading) return <SkeletonMinistries />
      if (ministries.isLoadingError || !ministries.data) {
        return (
          <NoticeErrorMinistries
            onRetry={retryMinistries}
            isRetrying={ministries.isRefetching}
          />
        )
      }
      const { data } = ministries
      const footnotes = getMinistryFootnotes(data)
      const formerCount =
        data.former_ministries.length + data.former_offices.length
      return (
        <div className="space-y-8">
          <ListMinistryEntries
            headingId="ministries"
            heading={MINISTRIES_HEADING}
            entries={data.ministries}
            isFormer={false}
            footnotes={footnotes}
          />
          <ListMinistryEntries
            headingId="portfolios"
            heading={PORTFOLIOS_HEADING}
            entries={data.portfolios}
            isFormer={false}
            footnotes={footnotes}
          />
          <ListMinistryEntries
            headingId="offices"
            heading={OFFICES_HEADING}
            entries={data.offices}
            isFormer={false}
            footnotes={footnotes}
          />
          {formerCount > 0 && (
            <details className="group border-separator border-t pt-3">
              <summary className="focus-visible:outline-ring flex cursor-pointer list-none items-center justify-between gap-2 rounded-sm outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid [&::-webkit-details-marker]:hidden">
                {MINISTRIES_FOLD_SUMMARY} (
                {formerCount.toLocaleString(NUMBER_LOCALE)})
                <ChevronDown
                  aria-hidden="true"
                  className="text-muted-foreground size-4 shrink-0 transition-transform duration-200 group-open:rotate-180"
                />
              </summary>
              <div className="mt-6 space-y-8">
                <ListMinistryEntries
                  headingId="former-ministries"
                  heading={FORMER_MINISTRIES_HEADING}
                  entries={data.former_ministries}
                  isFormer
                  footnotes={footnotes}
                />
                <ListMinistryEntries
                  headingId="former-offices"
                  heading={FORMER_OFFICES_HEADING}
                  entries={data.former_offices}
                  isFormer
                  footnotes={footnotes}
                />
              </div>
            </details>
          )}
          <ListMinistryNotes footnotes={footnotes} />
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title={MINISTRIES_TITLE}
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
                  <BreadcrumbPage>{MINISTRIES_TITLE}</BreadcrumbPage>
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
