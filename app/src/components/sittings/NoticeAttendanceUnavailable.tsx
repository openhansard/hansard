import { useGetCoverage } from '@/api/coverage/getCoverage'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { formatSittingDate, getToday } from '@/lib/format'
import { Users } from 'lucide-react'

export function NoticeAttendanceUnavailable() {
  const { data, isLoading } = useGetCoverage()
  const attendanceLastSittingDate = data?.attendance_last_sitting_date

  function renderDescription() {
    if (isLoading)
      return (
        <span className="invisible" aria-hidden="true">
          Attendance lists run up to {formatSittingDate(getToday())}.
        </span>
      )
    if (!attendanceLastSittingDate) return undefined
    return `Attendance lists run up to ${formatSittingDate(attendanceLastSittingDate)}.`
  }

  return (
    <NoticeEmpty
      icon={Users}
      title="Attendance isn't in the archive yet"
      description={renderDescription()}
      level="h3"
    />
  )
}
