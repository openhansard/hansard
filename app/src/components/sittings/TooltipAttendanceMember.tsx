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
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'
import { cn } from '@/lib/utils'

interface TooltipAttendanceMemberProps {
  rowKey: AttendanceRowKey
  name: string
}

export function TooltipAttendanceMember({
  rowKey,
  name,
}: TooltipAttendanceMemberProps) {
  const { isOpen, setIsOpen, triggerProps, contentProps } = useAdjacentTooltip()

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild {...triggerProps}>
        <span
          className={cn(
            ATTENDANCE_SQUARE_BASE_CLASS_NAME,
            ATTENDANCE_SQUARE_CLASS_NAMES[rowKey]
          )}
        />
      </TooltipTrigger>
      <TooltipContent {...contentProps}>{name}</TooltipContent>
    </Tooltip>
  )
}
