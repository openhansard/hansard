import type {
  AttendanceData,
  AttendanceLeaveNoteData,
} from '@/api/sittings/getSitting'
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
    offices: [],
    oath_place: null,
  }
}

function buildLeaveNote(
  printingSittingDate: string | null,
  startDate: string | null,
  endDate: string | null,
  endText: string | null
): AttendanceLeaveNoteData {
  return {
    printing_sitting_date: printingSittingDate,
    start_date: startDate,
    end_date: endDate,
    end_text: endText,
  }
}

function buildLeaveNoteText(
  isPresent: boolean,
  leaveNote: AttendanceLeaveNoteData
): string | null {
  const [present, absent] = buildAttendancePanelRows([
    { ...buildAttendance('Goh', isPresent), leave_note: leaveNote },
  ])
  return [...present.members, ...absent.members][0].leaveNoteText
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
      leaveNoteText: null,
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

describe('leave note text', () => {
  it('quotes this sitting for a range it prints', () => {
    expect(
      buildLeaveNoteText(
        false,
        buildLeaveNote(null, '2026-11-01', '2026-11-05', null)
      )
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent from 1 November 2026 to 5 November 2026.'
    )
  })

  it('gives one day with on', () => {
    expect(
      buildLeaveNoteText(
        false,
        buildLeaveNote(null, '2026-11-04', '2026-11-04', null)
      )
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent on 4 November 2026.'
    )
  })

  it('names the sitting that printed it when that is another sitting', () => {
    expect(
      buildLeaveNoteText(
        false,
        buildLeaveNote('2026-11-03', '2026-11-01', '2026-11-05', null)
      )
    ).toBe(
      'Leave granted: The record for the 3 November 2026 sitting says the member had permission to be absent from 1 November 2026 to 5 November 2026.'
    )
  })

  it('quotes the printed end of an open-ended grant', () => {
    expect(
      buildLeaveNoteText(
        false,
        buildLeaveNote(null, '2023-08-12', null, 'Till further notice')
      )
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent from 12 August 2023. It gives the end as "Till further notice".'
    )
  })

  it('leaves out the start when none is stored', () => {
    expect(
      buildLeaveNoteText(
        false,
        buildLeaveNote(null, null, null, 'Till further notice')
      )
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent. It gives the end as "Till further notice".'
    )
  })

  it('says there is no end date when no end wording is stored', () => {
    expect(
      buildLeaveNoteText(false, buildLeaveNote(null, '2023-08-12', null, null))
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent from 12 August 2023. It gives no end date.'
    )
  })

  it('says there are no dates when neither date nor end wording is stored', () => {
    expect(
      buildLeaveNoteText(false, buildLeaveNote(null, null, null, null))
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent. It gives no dates.'
    )
  })

  it('gives the end alone when no start is stored', () => {
    expect(
      buildLeaveNoteText(false, buildLeaveNote(null, null, '2026-11-05', null))
    ).toBe(
      'Leave granted: The record for this sitting says the member had permission to be absent until 5 November 2026.'
    )
  })

  it('gives a present member no note', () => {
    expect(
      buildLeaveNoteText(
        true,
        buildLeaveNote(null, '2026-11-01', '2026-11-05', null)
      )
    ).toBeNull()
  })

  it('gives each Absent square the note of its member', () => {
    const [, absent] = buildAttendancePanelRows([
      {
        ...buildAttendance('Goh', false),
        leave_note: buildLeaveNote(null, '2026-11-04', '2026-11-04', null),
      },
      buildAttendance('Toh', false),
    ])
    expect(absent.runs[0].map((member) => member.leaveNoteText)).toEqual([
      'Leave granted: The record for this sitting says the member had permission to be absent on 4 November 2026.',
      null,
    ])
  })
})
