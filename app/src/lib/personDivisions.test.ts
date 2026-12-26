import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { PersonDivisionData } from '@/api/people/getPersonDivisions'
import {
  DivisionCountSource,
  DivisionListStatus,
  DivisionVoteChoice,
} from '@/constants/divisions/enums'
import { ReportType } from '@/constants/reports/enums'
import { groupDivisionsByReport } from '@/lib/divisionRows'
import { getPersonVotes } from '@/lib/personDivisions'
import { describe, expect, it } from 'vitest'

function buildPersonDivision(
  id: number,
  vote_choice: DivisionVoteChoice,
  overrides: Partial<DivisionData> = {}
): PersonDivisionData {
  return {
    division: {
      id,
      sitting_date: '2025-02-04',
      parliament_number: 14,
      report_slug: 'bill-750',
      report_title: 'A Bill',
      report_type: ReportType.BILL,
      division_number: id,
      speech_ordinal: id,
      count_source: DivisionCountSource.PRINTED_LINE,
      printed_counts: '',
      ayes: 2,
      noes: 1,
      abstentions: 0,
      absent: null,
      paired: null,
      list_status: DivisionListStatus.STORED,
      question: null,
      label: 'Second reading',
      is_names_listed: true,
      is_same_votes_as_second_reading: false,
      ...overrides,
    },
    vote_choice,
  }
}

const THIRD_READING = {
  label: 'Third reading',
  is_same_votes_as_second_reading: true,
}

function getLabels(personDivisions: PersonDivisionData[]): string[] {
  return groupDivisionsByReport(getPersonVotes(personDivisions)).flatMap(
    (group) => group.rows.map((row) => row.label)
  )
}

describe('getPersonVotes', () => {
  it('puts two readings on which the member is listed alike in one row', () => {
    expect(
      getLabels([
        buildPersonDivision(1, DivisionVoteChoice.NO),
        buildPersonDivision(2, DivisionVoteChoice.NO, THIRD_READING),
      ])
    ).toEqual(['Second and third readings'])
  })

  it('keeps two rows when the member is absent on one and paired on the other', () => {
    expect(
      getLabels([
        buildPersonDivision(1, DivisionVoteChoice.ABSENT),
        buildPersonDivision(2, DivisionVoteChoice.PAIRED, THIRD_READING),
      ])
    ).toEqual(['Second reading', 'Third reading'])
  })

  it("keeps the third reading's own name when the second does not list the member", () => {
    expect(
      getLabels([
        buildPersonDivision(1, DivisionVoteChoice.ABSENT, {
          label: 'Amendment',
        }),
        buildPersonDivision(3, DivisionVoteChoice.ABSENT, THIRD_READING),
      ])
    ).toEqual(['Amendment', 'Third reading'])
    expect(
      getLabels([
        buildPersonDivision(3, DivisionVoteChoice.ABSENT, THIRD_READING),
      ])
    ).toEqual(['Third reading'])
  })

  it('gives how each vote lists the member', () => {
    expect(
      getPersonVotes([
        buildPersonDivision(1, DivisionVoteChoice.AYE),
        buildPersonDivision(2, DivisionVoteChoice.PAIRED),
      ]).map((vote) => vote.vote_choice)
    ).toEqual([DivisionVoteChoice.AYE, DivisionVoteChoice.PAIRED])
  })
})
