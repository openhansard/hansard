import type { AttendanceData } from '@/api/sittings/getSitting'
import { AttendanceRowKey } from '@/constants/sittings/enums'
import { buildAttendancePanelRows } from '@/lib/attendancePanel'
import { describe, expect, it } from 'vitest'

function buildAttendance(
  name: string,
  isPresent: boolean,
  constituency = '',
  personId: number | null = 1
): AttendanceData {
  return {
    name: `printed ${name}`,
    is_present: isPresent,
    constituency,
    person_id: personId,
    person_slug: personId === null ? '' : name.toLowerCase(),
    person_name: personId === null ? '' : name,
    leave_note: null,
  }
}

describe('buildAttendancePanelRows', () => {
  it('returns Present then Absent with a bare count each', () => {
    const rows = buildAttendancePanelRows([
      buildAttendance('Lee', true),
      buildAttendance('Goh', false),
      buildAttendance('Toh', true),
    ])
    expect(rows.map((row) => [row.key, row.countText])).toEqual([
      [AttendanceRowKey.PRESENT, '2'],
      [AttendanceRowKey.ABSENT, '1'],
    ])
  })

  it('keeps the order the sitting sends and each seat', () => {
    const [present] = buildAttendancePanelRows([
      buildAttendance('Toh', true, 'Rochore'),
      buildAttendance('Lee', true, 'Tanjong Pagar'),
    ])
    expect(present.members.map((member) => [member.name, member.seat])).toEqual(
      [
        ['Toh', 'Rochore'],
        ['Lee', 'Tanjong Pagar'],
      ]
    )
  })

  it('starts a new run of squares after ten members', () => {
    const [present] = buildAttendancePanelRows(
      Array.from({ length: 11 }, (_, index) =>
        buildAttendance(`Member ${index}`, true)
      )
    )
    expect(present.runs.map((run) => run.length)).toEqual([10, 1])
  })

  it('shows the printed name with no link for an unlinked member', () => {
    const [present] = buildAttendancePanelRows([
      buildAttendance('Rajah', true, '', null),
    ])
    expect(present.members[0]).toEqual({
      name: 'printed Rajah',
      personId: null,
      personSlug: null,
      seat: '',
    })
  })

  it('keeps an Absent row with no members when everyone attended', () => {
    const [, absent] = buildAttendancePanelRows([buildAttendance('Lee', true)])
    expect([absent.countText, absent.members, absent.runs]).toEqual([
      '0',
      [],
      [],
    ])
  })
})
