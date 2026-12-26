import type { DissentData } from '@/api/dissents/getAllDissents'
import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { PersonDivisionData } from '@/api/people/getPersonDivisions'
import {
  DivisionCountSource,
  DivisionListStatus,
  DivisionVoteChoice,
  RecordedDissentChoice,
} from '@/constants/divisions/enums'
import { ReportType } from '@/constants/reports/enums'
import { countPersonVotes, getPersonVotes } from '@/lib/personDivisions'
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

const PERSON_ID = 315

function buildDissent(
  id: number,
  overrides: Partial<DissentData> = {}
): DissentData {
  return {
    id,
    sitting_date: '2025-02-04',
    parliament_number: 14,
    report_slug: 'bill-750',
    report_title: 'A Bill',
    speech_ordinal: id,
    label: 'Clause 1',
    question_count: 1,
    decision: null,
    dissent_count: 0,
    abstention_count: 1,
    members: [
      {
        printed_name: 'Ms Lim',
        choice: RecordedDissentChoice.ABSTENTION,
        person_id: PERSON_ID,
        person_slug: 'lim',
        person_name: 'Lim',
        constituency: '',
        party: null,
      },
    ],
    minutes: null,
    ...overrides,
  }
}

function getLabels(
  personDivisions: PersonDivisionData[],
  dissents: DissentData[] = []
): string[] {
  return getPersonVotes(personDivisions, dissents, PERSON_ID).map(
    (vote) => vote.label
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
      getPersonVotes(
        [
          buildPersonDivision(1, DivisionVoteChoice.AYE),
          buildPersonDivision(2, DivisionVoteChoice.PAIRED),
        ],
        [],
        PERSON_ID
      ).map((vote) => vote.choice)
    ).toEqual([DivisionVoteChoice.AYE, DivisionVoteChoice.PAIRED])
  })

  it("puts an uncounted vote between the counted votes of its debate, in the debate's order", () => {
    expect(
      getLabels(
        [
          buildPersonDivision(1, DivisionVoteChoice.NO),
          buildPersonDivision(9, DivisionVoteChoice.NO, {
            label: 'Third reading',
          }),
        ],
        [buildDissent(5), buildDissent(7, { label: 'New clauses' })]
      )
    ).toEqual(['Second reading', 'Clause 1', 'New clauses', 'Third reading'])
  })

  it('lists the newest day first and keeps the reports of one day apart', () => {
    expect(
      getLabels(
        [
          buildPersonDivision(4, DivisionVoteChoice.NO),
          buildPersonDivision(2, DivisionVoteChoice.NO, {
            report_slug: 'motion-1',
            label: 'Motion',
          }),
        ],
        [
          buildDissent(9, { sitting_date: '2025-03-01', label: 'Later day' }),
          buildDissent(5),
        ]
      )
    ).toEqual(['Later day', 'Second reading', 'Clause 1', 'Motion'])
  })

  it('leaves out a dissent that names only other members', () => {
    expect(getPersonVotes([], [buildDissent(1)], PERSON_ID + 1)).toEqual([])
  })

  it('gives a division and a dissent with one id different keys', () => {
    const keys = getPersonVotes(
      [buildPersonDivision(1, DivisionVoteChoice.NO)],
      [buildDissent(1)],
      PERSON_ID
    ).map((vote) => vote.key)
    expect(new Set(keys).size).toBe(2)
  })
})

describe('countPersonVotes', () => {
  it('counts each question of a dissent row and each counted vote', () => {
    expect(
      countPersonVotes(
        [
          buildPersonDivision(1, DivisionVoteChoice.NO),
          buildPersonDivision(2, DivisionVoteChoice.NO, THIRD_READING),
        ],
        [buildDissent(5, { question_count: 3 })],
        PERSON_ID
      )
    ).toBe(5)
  })
})
