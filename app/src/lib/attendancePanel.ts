import type {
  AttendanceData,
  AttendanceLeaveNoteData,
} from '@/api/sittings/getSitting'
import { NUMBER_LOCALE } from '@/constants/constants'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import { type PanelMember, splitIntoRuns } from '@/lib/divisionPanel'
import { formatSittingDate } from '@/lib/format'

export interface AttendancePanelMember extends PanelMember {
  leaveNoteText: string | null
}

export interface AttendanceRow {
  key: AttendanceRowKey
  members: AttendancePanelMember[]
  runs: AttendancePanelMember[][]
  countText: string
}

function buildLeaveNoteEnd(
  endText: string | null,
  missingEndSentence: string
): string {
  return endText === null
    ? `. ${missingEndSentence}`
    : `. It gives the end as "${endText}".`
}

function buildLeaveNoteDates(leaveNote: AttendanceLeaveNoteData): string {
  const { start_date: startDate, end_date: endDate } = leaveNote
  if (startDate === null) {
    return endDate === null
      ? buildLeaveNoteEnd(leaveNote.end_text, 'It gives no dates.')
      : ` until ${formatSittingDate(endDate)}.`
  }
  if (endDate === null) {
    return ` from ${formatSittingDate(startDate)}${buildLeaveNoteEnd(leaveNote.end_text, 'It gives no end date.')}`
  }
  if (startDate === endDate) return ` on ${formatSittingDate(startDate)}.`
  return ` from ${formatSittingDate(startDate)} to ${formatSittingDate(endDate)}.`
}

function buildLeaveNoteText(leaveNote: AttendanceLeaveNoteData): string {
  const printingSitting =
    leaveNote.printing_sitting_date === null
      ? 'this sitting'
      : `the ${formatSittingDate(leaveNote.printing_sitting_date)} sitting`
  return `Leave granted. The record for ${printingSitting} says the member had permission to be absent${buildLeaveNoteDates(leaveNote)}`
}

function buildAttendanceMember(member: AttendanceData): AttendancePanelMember {
  const isLinked = member.person_id !== null
  return {
    name: isLinked ? member.person_name : member.name,
    personId: member.person_id,
    personSlug: isLinked ? member.person_slug : null,
    seat: member.constituency,
    leaveNoteText:
      member.is_present || member.leave_note === null
        ? null
        : buildLeaveNoteText(member.leave_note),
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
