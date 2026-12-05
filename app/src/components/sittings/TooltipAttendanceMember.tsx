import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { ATTENDANCE_SQUARE_CLASS_NAMES } from '@/constants/sittings/constants'
import type { AttendanceRowKey } from '@/constants/sittings/enums'
import { cn } from '@/lib/utils'

interface TooltipAttendanceMemberProps {
  rowKey: AttendanceRowKey
  name: string
}

export function TooltipAttendanceMember({
  rowKey,
  name,
}: TooltipAttendanceMemberProps) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span
          className={cn(
            'hover:ring-foreground hover:ring-offset-card box-border block size-2 shrink-0 rounded-xs hover:ring-2 hover:ring-offset-2',
            ATTENDANCE_SQUARE_CLASS_NAMES[rowKey]
          )}
        />
      </TooltipTrigger>
      <TooltipContent>{name}</TooltipContent>
    </Tooltip>
  )
}
