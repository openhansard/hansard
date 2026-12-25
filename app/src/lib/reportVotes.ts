import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import {
  ONLY_VOTE_LINK_LABEL,
  SECOND_READING_VOTE_LINK_LABEL,
  THIRD_READING_VOTE_LINK_LABEL,
} from '@/constants/divisions/constants'

// NOTE: "the Bill", because a vote that a clause be read a second time is not the Bill's second reading
const SECOND_READING_QUESTION_PATTERN =
  /the bill(, as amended,)? be (now )?read (a|the) second time/i
const THIRD_READING_QUESTION_PATTERN =
  /the bill(, as amended,)? be (now )?read (a|the) third time/i
const QUESTION_MATCH_LENGTH = 40

export interface ReportVote {
  ordinal: number
  anchor: string
  questionOrdinal: number
  label: string
}

interface CountedVote {
  ordinal: number
  questionText: string | null
}

function getCountedVotes(report: GetReportResponse): CountedVote[] {
  return [
    ...report.divisions.map((division) => ({
      ordinal: division.count_line_ordinal,
      questionText: division.question?.text ?? null,
    })),
    ...[
      ...report.division_notes,
      ...(report.divisions_without_names ?? []),
    ].map((vote) => ({
      ordinal: vote.count_line_ordinal,
      questionText: vote.question_text ?? null,
    })),
  ].sort((a, b) => a.ordinal - b.ordinal)
}

function getVoteLinkLabel(
  questionText: string | null,
  isOnlyVote: boolean
): string {
  if (questionText === null) return ONLY_VOTE_LINK_LABEL
  if (SECOND_READING_QUESTION_PATTERN.test(questionText)) {
    return SECOND_READING_VOTE_LINK_LABEL
  }
  if (THIRD_READING_QUESTION_PATTERN.test(questionText)) {
    return THIRD_READING_VOTE_LINK_LABEL
  }
  return isOnlyVote ? ONLY_VOTE_LINK_LABEL : questionText
}

function getLetters(text: string): string {
  return text.replace(/\W+/g, '')
}

// The last paragraph after the previous count and up to this one that prints the question
function findQuestionOrdinal(
  questionText: string | null,
  speeches: SpeechData[],
  previousOrdinal: number,
  ordinal: number
): number | undefined {
  const questionStart = getLetters(questionText?.split('\n').pop() ?? '').slice(
    0,
    QUESTION_MATCH_LENGTH
  )
  if (questionStart === '') return undefined
  return speeches
    .filter(
      (speech) =>
        speech.ordinal > previousOrdinal &&
        speech.ordinal <= ordinal &&
        getLetters(speech.transcript).includes(questionStart)
    )
    .pop()?.ordinal
}

// NOTE: every recorded vote of the report in the record's order. A label names what was voted on and never the result (ADR 0015). Where no paragraph prints the question, the vote starts at its count.
export function getReportVotes(report: GetReportResponse): ReportVote[] {
  const votes = getCountedVotes(report)
  return votes.map(({ ordinal, questionText }, voteIndex) => ({
    ordinal,
    anchor:
      report.speeches.find((speech) => speech.ordinal === ordinal)?.anchor ??
      '',
    questionOrdinal:
      findQuestionOrdinal(
        questionText,
        report.speeches,
        votes[voteIndex - 1]?.ordinal ?? -1,
        ordinal
      ) ?? ordinal,
    label: getVoteLinkLabel(questionText, votes.length === 1),
  }))
}
