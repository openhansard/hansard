import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'
import { PHONE_MEDIA_QUERY } from '@/constants/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

interface SheetVotesProps {
  label: string
  hiddenLabel: string
  reportTitle: string | null
  sittingDate: string
  isOpen: boolean
  onOpenChange: (isOpen: boolean) => void
  children: ReactNode
}

export function SheetVotes({
  label,
  hiddenLabel,
  reportTitle,
  sittingDate,
  isOpen,
  onOpenChange,
  children,
}: SheetVotesProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)

  return (
    <Sheet open={isOpen} onOpenChange={onOpenChange}>
      <SheetTrigger asChild>
        <button
          type="button"
          className={cn(
            DEFINED_TERM_CLASS_NAME,
            'focus-visible:outline-ring -my-0.5 cursor-pointer rounded-sm py-0.5 text-left align-top outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid'
          )}
        >
          {label}
          <span className="sr-only">{hiddenLabel}</span>
        </button>
      </SheetTrigger>
      <SheetContent
        side={isPhone ? 'bottom' : 'right'}
        className={cn('gap-0', isPhone && 'max-h-[90dvh]')}
      >
        <SheetHeader className="pr-12">
          <SheetTitle>{reportTitle}</SheetTitle>
          <SheetDescription>
            {label}, {formatSittingDate(sittingDate)}
          </SheetDescription>
        </SheetHeader>
        <div className="@container relative [scrollbar-gutter:stable] overflow-y-auto overscroll-contain px-4 pt-4 pb-5">
          {children}
        </div>
      </SheetContent>
    </Sheet>
  )
}
