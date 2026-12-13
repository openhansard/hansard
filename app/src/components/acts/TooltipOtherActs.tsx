import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { COLUMN_NOTE_TOOLTIP_DELAY_MS } from '@/constants/reports/constants'
import { formatOtherActCountShort } from '@/lib/actTimeline'
import type { MouseEvent } from 'react'
import { useState } from 'react'

const TRIGGER_CLASS_NAME =
  'text-muted-foreground hover:text-foreground focus-visible:outline-ring cursor-help rounded-sm text-sm tabular-nums underline decoration-dotted underline-offset-2 outline-hidden transition-colors duration-150 focus-visible:outline-1 focus-visible:outline-solid focus-visible:outline-offset-2'

interface TooltipOtherActsProps {
  actCount: number
}

export function TooltipOtherActs({ actCount }: TooltipOtherActsProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const otherActs = formatOtherActCountShort(actCount)
  if (otherActs === null) return null

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip
      open={isOpen}
      onOpenChange={setIsOpen}
      delayDuration={COLUMN_NOTE_TOOLTIP_DELAY_MS}
    >
      <TooltipTrigger asChild>
        <button
          type="button"
          className={TRIGGER_CLASS_NAME}
          onClick={openOnClick}
        >
          {otherActs.label}
          <span className="sr-only">, {otherActs.note}</span>
        </button>
      </TooltipTrigger>
      <TooltipContent className="max-w-72">{otherActs.note}</TooltipContent>
    </Tooltip>
  )
}
