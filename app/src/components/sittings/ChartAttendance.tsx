import type { AttendanceData } from '@/api/sittings/getSitting'
import { ListPanelMembers } from '@/components/layout/ListPanelMembers'
import { RowPanel } from '@/components/layout/RowPanel'
import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { TooltipAbsentMember } from '@/components/sittings/TooltipAbsentMember'
import { TooltipAttendanceMember } from '@/components/sittings/TooltipAttendanceMember'
import { ABSENCE_DEFINITION } from '@/constants/constants'
import { ATTENDANCE_ROW_LABELS } from '@/constants/sittings/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import {
  type AttendancePanelMember,
  type AttendanceRow,
  buildAttendancePanelRows,
} from '@/lib/attendancePanel'

interface ChartAttendanceProps {
  attendance: AttendanceData[]
  sittingDate: string
  parliamentNumber: number
}

function renderLabel(row: AttendanceRow) {
  const label = ATTENDANCE_ROW_LABELS[row.key]
  if (row.key !== AttendanceRowKey.ABSENT) return label
  return <TooltipRowDefinition term={label} definition={ABSENCE_DEFINITION} />
}

function renderSquare(
  rowKey: AttendanceRowKey,
  member: AttendancePanelMember,
  memberIndex: number
) {
  return rowKey === AttendanceRowKey.ABSENT ? (
    <TooltipAbsentMember
      key={memberIndex}
      name={member.name}
      leaveNoteText={member.leaveNoteText}
    />
  ) : (
    <TooltipAttendanceMember
      key={memberIndex}
      rowKey={rowKey}
      name={member.name}
    />
  )
}

function renderSquares(row: AttendanceRow) {
  if (row.members.length === 0) return null
  return row.runs.map((run, runIndex) => (
    <span key={runIndex} className="flex gap-0.5">
      {run.map((member, memberIndex) =>
        renderSquare(row.key, member, memberIndex)
      )}
    </span>
  ))
}

function renderLeaveNote(member: AttendancePanelMember) {
  return member.leaveNoteText === null ? null : (
    <span className="sr-only">. {member.leaveNoteText}</span>
  )
}

function renderNames(
  row: AttendanceRow,
  sittingDate: string,
  parliamentNumber: number
) {
  if (row.members.length === 0) return null
  return (
    <ListPanelMembers
      members={row.members}
      personCardSitting={{ sittingDate, parliamentNumber }}
      renderMemberNote={renderLeaveNote}
    />
  )
}

export function ChartAttendance({
  attendance,
  sittingDate,
  parliamentNumber,
}: ChartAttendanceProps) {
  return (
    <div className="@container min-w-0">
      <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
        <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
          {buildAttendancePanelRows(attendance).map((row) => (
            <RowPanel
              key={row.key}
              label={renderLabel(row)}
              squares={renderSquares(row)}
              countText={row.countText}
              hasRuleAbove={false}
            >
              {renderNames(row, sittingDate, parliamentNumber)}
            </RowPanel>
          ))}
        </div>
      </div>
    </div>
  )
}
