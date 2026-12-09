import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { OfficeChartPrinting } from '@/lib/officeChart'
import { cn } from '@/lib/utils'
import type { CSSProperties, MouseEvent } from 'react'
import { useState } from 'react'

interface ChartRecordBarProps {
  style: CSSProperties
  label: string
  title: string
  lines: string[]
  note: string
  printings?: OfficeChartPrinting[]
}

// Closes as the pointer leaves the bar and lets the pointer through, or a slide across the chart shows the last bar's lines (TooltipSeatsMember)
export function ChartRecordBar({
  style,
  label,
  title,
  lines,
  note,
  printings = [],
}: ChartRecordBarProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const shownLines = lines.filter((line) => line !== '')
  const spokenLines = [
    ...shownLines,
    ...printings.flatMap((printing) => [printing.title, ...printing.lines]),
  ]

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen} disableHoverableContent>
      <TooltipTrigger asChild>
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
        hideWhenDetached
        aria-label={`${spokenLines.join(', ')}${note === '' ? '' : `. ${note}`}`}
        className="pointer-events-none max-w-72 text-left"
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
        {note !== '' && <p className="mt-2">{note}</p>}
      </TooltipContent>
    </Tooltip>
  )
}
