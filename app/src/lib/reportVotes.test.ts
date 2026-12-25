import type { GetReportResponse } from '@/api/reports/getReport'
import { getReportVotes } from '@/lib/reportVotes'
import { describe, expect, it } from 'vitest'

const SECOND_READING =
  'Question put, "That the Bill be now read a Second time."'
const THIRD_READING =
  'Question put, "That the Bill, as amended, be now read the Third time."'
const CLAUSE = 'Question put, "That the clause be read a Second time."'
const AMENDMENT =
  'Question put, "That the words proposed to be left out, be left out."'

interface VoteFixture {
  ordinal: number
  question: string | null
}

interface ReportFixture {
  named?: VoteFixture[]
  disagreeing?: VoteFixture[]
  unnamed?: VoteFixture[]
  transcripts?: [number, string][]
}

function buildReport({
  named = [],
  disagreeing = [],
  unnamed,
  transcripts = [],
}: ReportFixture): GetReportResponse {
  return {
    speeches: transcripts.map(([ordinal, transcript]) => ({
      ordinal,
      transcript,
      anchor: `anchor ${ordinal}`,
    })),
    divisions: named.map(({ ordinal, question }) => ({
      count_line_ordinal: ordinal,
      question: question === null ? null : { text: question },
    })),
    division_notes: disagreeing.map(({ ordinal, question }) => ({
      count_line_ordinal: ordinal,
      question_text: question,
    })),
    divisions_without_names: unnamed?.map(({ ordinal, question }) => ({
      count_line_ordinal: ordinal,
      question_text: question,
    })),
  } as unknown as GetReportResponse
}

function getLabels(report: GetReportResponse): string[] {
  return getReportVotes(report).map((vote) => vote.label)
}

describe('getReportVotes', () => {
  it('lists every vote of the report in the order the record counts them', () => {
    const report = buildReport({
      named: [{ ordinal: 30, question: AMENDMENT }],
      disagreeing: [{ ordinal: 20, question: AMENDMENT }],
      unnamed: [{ ordinal: 10, question: AMENDMENT }],
    })
    expect(getReportVotes(report).map((vote) => vote.ordinal)).toEqual([
      10, 20, 30,
    ])
  })

  it('takes an answer cached before votes without names were sent', () => {
    const report = buildReport({
      named: [{ ordinal: 30, question: SECOND_READING }],
    })
    expect(getReportVotes(report).map((vote) => vote.ordinal)).toEqual([30])
  })

  it("names a Bill's vote by its reading", () => {
    const report = buildReport({
      named: [{ ordinal: 10, question: SECOND_READING }],
      disagreeing: [{ ordinal: 20, question: THIRD_READING }],
    })
    expect(getLabels(report)).toEqual(['Second reading', 'Third reading'])
  })

  it('names one of several votes by the question as printed', () => {
    const report = buildReport({
      named: [
        { ordinal: 10, question: CLAUSE },
        { ordinal: 20, question: AMENDMENT },
      ],
    })
    expect(getLabels(report)).toEqual([CLAUSE, AMENDMENT])
  })

  it('does not print the question of the only vote', () => {
    const report = buildReport({
      named: [{ ordinal: 10, question: AMENDMENT }],
    })
    expect(getLabels(report)).toEqual(['Go to the vote'])
  })

  it('still names a vote whose question is not known', () => {
    const report = buildReport({
      named: [
        { ordinal: 10, question: null },
        { ordinal: 20, question: AMENDMENT },
      ],
    })
    expect(getLabels(report)).toEqual(['Go to the vote', AMENDMENT])
  })

  it('finds the last paragraph before the count that prints the question', () => {
    const report = buildReport({
      named: [{ ordinal: 14, question: SECOND_READING }],
      transcripts: [
        [11, SECOND_READING],
        [12, `_${SECOND_READING}_`],
        [13, 'The House divided.'],
        [14, 'Ayes, 2; Noes, 1.'],
      ],
    })
    const [vote] = getReportVotes(report)
    expect(vote.questionOrdinal).toBe(12)
    expect(vote.anchor).toBe('anchor 14')
  })

  it('does not take a question printed before the previous vote', () => {
    const report = buildReport({
      named: [
        { ordinal: 12, question: SECOND_READING },
        { ordinal: 15, question: SECOND_READING },
      ],
      transcripts: [
        [11, SECOND_READING],
        [12, 'Ayes, 2; Noes, 1.'],
        [15, 'Ayes, 3; Noes, 1.'],
      ],
    })
    expect(getReportVotes(report).map((vote) => vote.questionOrdinal)).toEqual([
      11, 15,
    ])
  })
})
