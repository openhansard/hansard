import { AttendanceRowKey } from '@/constants/sittings/enums'

export const ATTENDANCE_ROW_LABELS: Record<AttendanceRowKey, string> = {
  [AttendanceRowKey.PRESENT]: 'Present',
  [AttendanceRowKey.ABSENT]: 'Absent',
}
