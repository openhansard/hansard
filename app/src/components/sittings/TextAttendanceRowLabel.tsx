import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { ABSENCE_DEFINITION } from '@/constants/constants'
import { ATTENDANCE_ROW_LABELS } from '@/constants/sittings/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'

interface TextAttendanceRowLabelProps {
  rowKey: AttendanceRowKey
}

export function TextAttendanceRowLabel({
  rowKey,
}: TextAttendanceRowLabelProps) {
  const label = ATTENDANCE_ROW_LABELS[rowKey]
  if (rowKey !== AttendanceRowKey.ABSENT) return label
  return <TooltipRowDefinition term={label} definition={ABSENCE_DEFINITION} />
}
