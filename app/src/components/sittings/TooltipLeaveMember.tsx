import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  ATTENDANCE_SQUARE_BASE_CLASS_NAME,
  LEAVE_SQUARE_CLASS_NAME,
} from '@/constants/sittings/constants'
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'
import { cn } from '@/lib/utils'
import type { MouseEvent } from 'react'

interface TooltipLeaveMemberProps {
  name: string
  leaveNoteText: string
}

// An Absent square whose printed permission covers the sitting. A tap opens
// the note, since a phone has no hover. A square with no note keeps the row's
// tap, which opens the names list.
export function TooltipLeaveMember({
  name,
  leaveNoteText,
}: TooltipLeaveMemberProps) {
  const { isOpen, openTooltip, setIsOpen, triggerProps, contentProps } =
    useAdjacentTooltip()

  function openOnClick(event: MouseEvent<HTMLSpanElement>) {
    event.preventDefault()
    event.stopPropagation()
    openTooltip()
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild {...triggerProps}>
        <span
          className={cn(
            ATTENDANCE_SQUARE_BASE_CLASS_NAME,
            LEAVE_SQUARE_CLASS_NAME,
            isOpen && 'ring-foreground ring-offset-card ring-2 ring-offset-2'
          )}
          onClick={openOnClick}
        />
      </TooltipTrigger>
      <TooltipContent {...contentProps} className="max-w-72 text-left">
        <p className="font-medium">{name}</p>
        <p>{leaveNoteText}</p>
      </TooltipContent>
    </Tooltip>
  )
}
