import type { AttendanceData } from '@/api/sittings/getSitting'
import { NUMBER_LOCALE } from '@/constants/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import { type PanelMember, splitIntoRuns } from '@/lib/divisionPanel'

export interface AttendanceRow {
  key: AttendanceRowKey
  members: PanelMember[]
  runs: PanelMember[][]
  countText: string
}

function buildAttendanceMember(member: AttendanceData): PanelMember {
  const isLinked = member.person_id !== null
  return {
    name: isLinked ? member.person_name : member.name,
    personId: member.person_id,
    personSlug: isLinked ? member.person_slug : null,
    seat: member.constituency,
  }
}

function buildAttendanceRow(
  key: AttendanceRowKey,
  attendance: AttendanceData[]
): AttendanceRow {
  const members = attendance.map(buildAttendanceMember)
  return {
    key,
    members,
    runs: splitIntoRuns(members),
    countText: members.length.toLocaleString(NUMBER_LOCALE),
  }
}

export function buildAttendancePanelRows(
  attendance: AttendanceData[]
): AttendanceRow[] {
  return [
    buildAttendanceRow(
      AttendanceRowKey.PRESENT,
      attendance.filter((member) => member.is_present)
    ),
    buildAttendanceRow(
      AttendanceRowKey.ABSENT,
      attendance.filter((member) => !member.is_present)
    ),
  ]
}
