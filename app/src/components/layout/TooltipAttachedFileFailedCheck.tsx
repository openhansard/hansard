import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  ATTACHED_FILE_FAILED_CHECK_MARK_LABEL,
  ATTACHED_FILE_FAILED_CHECK_TOOLTIP_DELAY_MS,
  LINK_CLASS_NAME,
} from '@/constants/constants'
import { cn } from '@/lib/utils'
import type { MouseEvent } from 'react'
import { useState } from 'react'

interface TooltipAttachedFileFailedCheckProps {
  text: string
}

// Wikipedia's dead link mark keeps its check date in a hover title, which a
// phone cannot reach, so this one opens on a tap as well.
export function TooltipAttachedFileFailedCheck({
  text,
}: TooltipAttachedFileFailedCheckProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <sup className="ml-1 text-xs whitespace-nowrap">
      [
      <Tooltip
        open={isOpen}
        onOpenChange={setIsOpen}
        delayDuration={ATTACHED_FILE_FAILED_CHECK_TOOLTIP_DELAY_MS}
      >
        <TooltipTrigger asChild>
          <button
            type="button"
            className={cn(LINK_CLASS_NAME, 'cursor-help italic')}
            onClick={openOnClick}
          >
            {ATTACHED_FILE_FAILED_CHECK_MARK_LABEL}
            <span className="sr-only">: {text}</span>
          </button>
        </TooltipTrigger>
        <TooltipContent className="max-w-72">{text}</TooltipContent>
      </Tooltip>
      ]
    </sup>
  )
}
