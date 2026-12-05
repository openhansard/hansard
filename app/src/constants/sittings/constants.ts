import { AttendanceRowKey } from '@/constants/sittings/enums'

export const ATTENDANCE_ROW_LABELS: Record<AttendanceRowKey, string> = {
  [AttendanceRowKey.PRESENT]: 'Present',
  [AttendanceRowKey.ABSENT]: 'Absent',
}

export const ATTENDANCE_SQUARE_CLASS_NAMES: Record<AttendanceRowKey, string> = {
  [AttendanceRowKey.PRESENT]: 'bg-chart-bar',
  [AttendanceRowKey.ABSENT]: 'bg-card border-muted-foreground border-[1.5px]',
}

export const LEAVE_NOTE_TRIGGER_LABEL = 'permission'

export const LEAVE_NOTE_TOOLTIP_DELAY_MS = 500
