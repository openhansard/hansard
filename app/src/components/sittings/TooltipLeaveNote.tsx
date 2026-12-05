import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  LEAVE_NOTE_TOOLTIP_DELAY_MS,
  LEAVE_NOTE_TRIGGER_LABEL,
} from '@/constants/sittings/constants'
import type { MouseEvent } from 'react'
import { useState } from 'react'

const TRIGGER_CLASS_NAME =
  'text-muted-foreground hover:text-foreground focus-visible:outline-ring cursor-help rounded-sm text-xs leading-6 underline decoration-dotted underline-offset-2 outline-hidden transition-colors duration-150 focus-visible:outline-1 focus-visible:outline-solid focus-visible:outline-offset-2'

interface TooltipLeaveNoteProps {
  text: string
}

export function TooltipLeaveNote({ text }: TooltipLeaveNoteProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip
      open={isOpen}
      onOpenChange={setIsOpen}
      delayDuration={LEAVE_NOTE_TOOLTIP_DELAY_MS}
    >
      <TooltipTrigger asChild>
        <button
          type="button"
          className={TRIGGER_CLASS_NAME}
          onClick={openOnClick}
        >
          {LEAVE_NOTE_TRIGGER_LABEL}
          <span className="sr-only">: {text}</span>
        </button>
      </TooltipTrigger>
      <TooltipContent className="max-w-72">{text}</TooltipContent>
    </Tooltip>
  )
}
