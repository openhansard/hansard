import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetPersonPrintedRanges } from '@/api/people/getPersonPrintedRanges'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { ChartOffices } from '@/components/people/ChartOffices'
import { NoticeErrorPersonOffices } from '@/components/people/NoticeErrorPersonOffices'
import { SkeletonOffices } from '@/components/people/SkeletonOffices'
import { useAllPersonBills } from '@/hooks/useAllPersonBills'

interface SectionOfficesProps {
  personId: number
}

export function SectionOffices({ personId }: SectionOfficesProps) {
  const printedRanges = useGetPersonPrintedRanges({ person_id: personId })
  const parliaments = useGetAllParliaments()
  const { bills } = useAllPersonBills(personId)

  function retryOffices() {
    if (printedRanges.isLoadingError) void printedRanges.refetch()
    if (parliaments.isLoadingError) void parliaments.refetch()
    if (bills.isLoadingError) void bills.refetch()
    else if (bills.isFetchNextPageError) void bills.fetchNextPage()
  }

  function renderOffices() {
    if (
      printedRanges.isLoadingError ||
      parliaments.isLoadingError ||
      bills.isLoadingError ||
      bills.isFetchNextPageError
    ) {
      return (
        <NoticeErrorPersonOffices
          onRetry={retryOffices}
          isRetrying={
            printedRanges.isRefetching ||
            parliaments.isRefetching ||
            bills.isRefetching ||
            bills.isFetchingNextPage
          }
        />
      )
    }
    if (!printedRanges.data) return <SkeletonOffices />
    const { memberships } = printedRanges.data
    if (memberships.every((membership) => membership.ranges.length === 0)) {
      return <p className="text-muted-foreground text-sm">None</p>
    }
    if (!parliaments.data || !bills.data || bills.hasNextPage) {
      return <SkeletonOffices />
    }
    return (
      <ChartOffices
        memberships={memberships}
        billParliamentNumbers={bills.data.pages.flatMap((page) =>
          page.bills.map((bill) => bill.reports[0].parliament_number)
        )}
        parliaments={parliaments.data.parliaments}
      />
    )
  }

  return (
    <section aria-labelledby="offices" className="space-y-2">
      <HeadingSection
        id="offices"
        name="Offices"
        headingClassName="font-serif text-xl lg:text-2xl"
      />
      {renderOffices()}
    </section>
  )
}
