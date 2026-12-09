import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  ATTENDANCE_SQUARE_BASE_CLASS_NAME,
  ATTENDANCE_SQUARE_CLASS_NAMES,
} from '@/constants/sittings/constants'
import type { AttendanceRowKey } from '@/constants/sittings/enums'
import { cn } from '@/lib/utils'

interface TooltipAttendanceMemberProps {
  rowKey: AttendanceRowKey
  name: string
}

// Radix keeps a hoverable tooltip open while the pointer heads toward it, and the slide-in covers the square, so a pointer sliding along a row was shown the last square's name. This one closes as the pointer leaves and lets the pointer through
export function TooltipAttendanceMember({
  rowKey,
  name,
}: TooltipAttendanceMemberProps) {
  return (
    <Tooltip disableHoverableContent>
      <TooltipTrigger asChild>
        <span
          className={cn(
            ATTENDANCE_SQUARE_BASE_CLASS_NAME,
            ATTENDANCE_SQUARE_CLASS_NAMES[rowKey]
          )}
        />
      </TooltipTrigger>
      <TooltipContent className="pointer-events-none">{name}</TooltipContent>
    </Tooltip>
  )
}
