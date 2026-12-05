import type { AttendanceData } from '@/api/sittings/getSitting'
import { RowPanel } from '@/components/layout/RowPanel'
import { TextPanelMember } from '@/components/layout/TextPanelMember'
import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { TooltipAttendanceMember } from '@/components/sittings/TooltipAttendanceMember'
import { ABSENCE_DEFINITION } from '@/constants/constants'
import { PANEL_NAMES_LIST_CLASS_NAME } from '@/constants/layout/constants'
import { ATTENDANCE_ROW_LABELS } from '@/constants/sittings/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import {
  type AttendanceRow,
  buildAttendancePanelRows,
} from '@/lib/attendancePanel'

interface ChartAttendanceProps {
  attendance: AttendanceData[]
}

function renderLabel(row: AttendanceRow) {
  const label = ATTENDANCE_ROW_LABELS[row.key]
  if (row.key !== AttendanceRowKey.ABSENT) return label
  return <TooltipRowDefinition term={label} definition={ABSENCE_DEFINITION} />
}

function renderSquares(row: AttendanceRow) {
  if (row.members.length === 0) return null
  return row.runs.map((run, runIndex) => (
    <span key={runIndex} className="flex gap-0.5">
      {run.map((member, memberIndex) => (
        <TooltipAttendanceMember
          key={memberIndex}
          rowKey={row.key}
          name={member.name}
        />
      ))}
    </span>
  ))
}

function renderNames(row: AttendanceRow) {
  if (row.members.length === 0) return null
  return (
    <ul className={PANEL_NAMES_LIST_CLASS_NAME}>
      {row.members.map((member, memberIndex) => (
        <li key={memberIndex} className="break-inside-avoid">
          <TextPanelMember member={member} />
        </li>
      ))}
    </ul>
  )
}

export function ChartAttendance({ attendance }: ChartAttendanceProps) {
  return (
    <div className="@container max-w-[70ch] min-w-0">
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
              {renderNames(row)}
            </RowPanel>
          ))}
        </div>
      </div>
    </div>
  )
}
