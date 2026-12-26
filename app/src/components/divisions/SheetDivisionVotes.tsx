import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetDivision } from '@/api/divisions/getDivision'
import { SheetVotes } from '@/components/divisions/SheetVotes'
import { NoticeError } from '@/components/layout/NoticeError'
import { ListDivisionVotes } from '@/components/reports/ListDivisionVotes'
import { Spinner } from '@/components/ui/spinner'
import { getPanelDivision } from '@/lib/divisionRows'
import { useState } from 'react'

interface SheetDivisionVotesProps {
  division: DivisionData
  reportSlug: string
  divisionNumber: number
  label: string
}

export function SheetDivisionVotes({
  division,
  reportSlug,
  divisionNumber,
  label,
}: SheetDivisionVotesProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const { data, isLoadingError, isRefetching, refetch } = useGetDivision(
    { report_slug: reportSlug, division_number: divisionNumber },
    isOpen
  )

  function retryVotes() {
    void refetch()
  }

  function renderVotes() {
    if (isLoadingError) {
      return (
        <NoticeError
          title="Couldn't load this vote"
          description="Try again in a moment."
          onRetry={retryVotes}
          isRetrying={isRefetching}
          level="h3"
        />
      )
    }
    if (!data) {
      return (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      )
    }
    return (
      <ListDivisionVotes
        division={getPanelDivision(data)}
        reportType={data.report_type}
      />
    )
  }

  return (
    <SheetVotes
      label={label}
      hiddenLabel=", show how each member voted"
      reportTitle={division.report_title}
      sittingDate={division.sitting_date}
      isOpen={isOpen}
      onOpenChange={setIsOpen}
    >
      {renderVotes()}
    </SheetVotes>
  )
}
