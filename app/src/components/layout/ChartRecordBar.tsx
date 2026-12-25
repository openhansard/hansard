import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { OFFICE_DATES_NOTE } from '@/constants/constants'
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'
import type { OfficeChartPrinting } from '@/lib/officeChart'
import { cn } from '@/lib/utils'
import type { CSSProperties, MouseEvent } from 'react'

interface ChartRecordBarProps {
  style: CSSProperties
  label: string
  title: string
  lines: string[]
  note: string
  printings?: OfficeChartPrinting[]
  isOffice?: boolean
}

export function ChartRecordBar({
  style,
  label,
  title,
  lines,
  note,
  printings = [],
  isOffice = false,
}: ChartRecordBarProps) {
  const { isOpen, openTooltip, setIsOpen, triggerProps, contentProps } =
    useAdjacentTooltip()
  const shownLines = lines.filter((line) => line !== '')
  const spokenLines = [
    ...shownLines,
    ...printings.flatMap((printing) => [printing.title, ...printing.lines]),
  ]

  const notes = [note, isOffice ? OFFICE_DATES_NOTE : ''].filter(
    (shownNote) => shownNote !== ''
  )

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    openTooltip()
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild {...triggerProps}>
        <button
          type="button"
          aria-label={label}
          style={style}
          className={cn(
            'before:bg-chart-bar hover:before:bg-chart-bar-hover focus-visible:before:outline-ring absolute inset-y-0 min-w-2 outline-hidden before:absolute before:inset-x-0 before:top-1/2 before:h-2 before:-translate-y-1/2 before:rounded-xs focus-visible:before:outline-1 focus-visible:before:outline-offset-2 focus-visible:before:outline-solid',
            isOpen && 'before:bg-chart-bar-hover',
            note !== '' && 'z-10'
          )}
          onClick={openOnClick}
        />
      </TooltipTrigger>
      <TooltipContent
        {...contentProps}
        hideWhenDetached
        aria-label={[spokenLines.join(', '), ...notes].join('. ')}
        // NOTE: the office dates note makes the longest office box too tall for a phone at the usual width, so office boxes are wider
        className={cn(
          'max-w-72 text-left',
          isOffice && 'max-w-[min(21rem,calc(100vw-1rem))]'
        )}
      >
        <p className="font-medium">{title}</p>
        {shownLines.map((line) => (
          <p key={line}>{line}</p>
        ))}
        {printings.map((printing) => (
          <div key={printing.title} className="mt-2">
            <p>{printing.title}</p>
            {printing.lines.map((line) => (
              <p key={line}>{line}</p>
            ))}
          </div>
        ))}
        {notes.map((shownNote) => (
          <p key={shownNote} className="mt-2 whitespace-pre-line">
            {shownNote}
          </p>
        ))}
      </TooltipContent>
    </Tooltip>
  )
}
