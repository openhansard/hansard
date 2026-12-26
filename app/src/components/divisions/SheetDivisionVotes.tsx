import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { useGetDivision } from '@/api/divisions/getDivision'
import { NoticeError } from '@/components/layout/NoticeError'
import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { ListDivisionVotes } from '@/components/reports/ListDivisionVotes'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'
import { Spinner } from '@/components/ui/spinner'
import { PHONE_MEDIA_QUERY } from '@/constants/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { getPanelDivision } from '@/lib/divisionRows'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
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
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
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
    <Sheet open={isOpen} onOpenChange={setIsOpen}>
      <SheetTrigger asChild>
        <button
          type="button"
          className={cn(
            DEFINED_TERM_CLASS_NAME,
            'focus-visible:outline-ring -my-0.5 cursor-pointer rounded-sm py-0.5 text-left align-top outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid'
          )}
        >
          {label}
          <span className="sr-only">, show how each member voted</span>
        </button>
      </SheetTrigger>
      <SheetContent
        side={isPhone ? 'bottom' : 'right'}
        className={cn('gap-0', isPhone && 'max-h-[90dvh]')}
      >
        <SheetHeader className="pr-12">
          <SheetTitle>{division.report_title}</SheetTitle>
          <SheetDescription>
            {label}, {formatSittingDate(division.sitting_date)}
          </SheetDescription>
        </SheetHeader>
        <div className="@container [scrollbar-gutter:stable] overflow-y-auto px-4 pt-4 pb-5">
          {renderVotes()}
        </div>
      </SheetContent>
    </Sheet>
  )
}
