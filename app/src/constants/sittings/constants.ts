import { AttendanceRowKey } from '@/constants/sittings/enums'

export const ATTENDANCE_ROW_LABELS: Record<AttendanceRowKey, string> = {
  [AttendanceRowKey.PRESENT]: 'Present',
  [AttendanceRowKey.ABSENT]: 'Absent',
}

export const ABSENT_ROW_TOOLTIP_TEXT =
  'Leave and official duties are two of many reasons for absence.'

export const ATTENDANCE_SQUARE_BASE_CLASS_NAME =
  'hover:ring-foreground hover:ring-offset-card box-border block size-2 shrink-0 rounded-xs hover:ring-2 hover:ring-offset-2'

export const ATTENDANCE_SQUARE_CLASS_NAMES: Record<AttendanceRowKey, string> = {
  [AttendanceRowKey.PRESENT]: 'bg-chart-bar',
  [AttendanceRowKey.ABSENT]: 'bg-card border-muted-foreground border-[1.5px]',
}

export const LEAVE_SQUARE_CLASS_NAME = 'bg-attendance-leave'

// The first day Parliament lists a Votes and Proceedings file online
export const MINUTES_FIRST_SITTING = '2005-01-12'

// The first sitting Parliament gives a start time for
export const START_TIME_FIRST_SITTING = '2012-09-10'

export const SITTINGS_FEED_PATH = '/sittings/feed.xml'

export const SITTING_SEARCH_LINK_TEXT = 'Search this sitting'

export const PREVIOUS_SITTING_LABEL = 'Previous sitting'
export const NEXT_SITTING_LABEL = 'Next sitting'
