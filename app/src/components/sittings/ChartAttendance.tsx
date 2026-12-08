import type { AttendanceData } from '@/api/sittings/getSitting'
import { ListPanelMembers } from '@/components/layout/ListPanelMembers'
import { RowPanel } from '@/components/layout/RowPanel'
import { TextAttendanceRowLabel } from '@/components/sittings/TextAttendanceRowLabel'
import { TooltipAttendanceMember } from '@/components/sittings/TooltipAttendanceMember'
import { TooltipLeaveMember } from '@/components/sittings/TooltipLeaveMember'
import type { AttendanceRowKey } from '@/constants/sittings/enums'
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

function renderSquare(
  rowKey: AttendanceRowKey,
  member: AttendancePanelMember,
  memberIndex: number
) {
  return member.leaveNoteText !== null ? (
    <TooltipLeaveMember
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
              label={<TextAttendanceRowLabel rowKey={row.key} />}
              squares={renderSquares(row)}
              countText={row.countText}
              hasRuleAbove={false}
              hasFullWidthNames={false}
            >
              {renderNames(row, sittingDate, parliamentNumber)}
            </RowPanel>
          ))}
        </div>
      </div>
    </div>
  )
}
