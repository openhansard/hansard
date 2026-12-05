import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  ATTENDANCE_SQUARE_BASE_CLASS_NAME,
  ATTENDANCE_SQUARE_CLASS_NAMES,
  LEAVE_SQUARE_CLASS_NAME,
} from '@/constants/sittings/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import { cn } from '@/lib/utils'
import type { MouseEvent } from 'react'
import { useState } from 'react'

interface TooltipAbsentMemberProps {
  name: string
  leaveNoteText: string | null
}

export function TooltipAbsentMember({
  name,
  leaveNoteText,
}: TooltipAbsentMemberProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)

  function openOnClick(event: MouseEvent<HTMLSpanElement>) {
    event.preventDefault()
    event.stopPropagation()
    setIsOpen(true)
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild>
        <span
          className={cn(
            ATTENDANCE_SQUARE_BASE_CLASS_NAME,
            leaveNoteText === null
              ? ATTENDANCE_SQUARE_CLASS_NAMES[AttendanceRowKey.ABSENT]
              : LEAVE_SQUARE_CLASS_NAME,
            isOpen && 'ring-foreground ring-offset-card ring-2 ring-offset-2'
          )}
          onClick={openOnClick}
        />
      </TooltipTrigger>
      {leaveNoteText === null ? (
        <TooltipContent>{name}</TooltipContent>
      ) : (
        <TooltipContent className="max-w-72 text-left">
          <p className="font-medium">{name}</p>
          <p>{leaveNoteText}</p>
        </TooltipContent>
      )}
    </Tooltip>
  )
}
