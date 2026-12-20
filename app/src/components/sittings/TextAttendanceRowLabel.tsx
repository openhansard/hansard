import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import {
  ABSENT_ROW_TOOLTIP_TEXT,
  ATTENDANCE_ROW_LABELS,
} from '@/constants/sittings/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'

interface TextAttendanceRowLabelProps {
  rowKey: AttendanceRowKey
}

export function TextAttendanceRowLabel({
  rowKey,
}: TextAttendanceRowLabelProps) {
  const label = ATTENDANCE_ROW_LABELS[rowKey]
  if (rowKey !== AttendanceRowKey.ABSENT) return label
  return (
    <TooltipRowDefinition term={label} definition={ABSENT_ROW_TOOLTIP_TEXT} />
  )
}
