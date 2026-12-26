import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { GetDivisionResponse } from '@/api/divisions/getDivision'
import type { ReportDivisionData } from '@/api/reports/getReport'
import {
  SECOND_AND_THIRD_READING_LABEL,
  UNNAMED_VOTE_LABEL,
} from '@/constants/divisions/constants'
import { DivisionVoteListSource } from '@/constants/divisions/enums'

interface DivisionTableRow<TDivision extends DivisionData> {
  division: TDivision
  label: string
}

interface DivisionReportGroup<TDivision extends DivisionData> {
  key: string
  rows: DivisionTableRow<TDivision>[]
}

interface VoteOfReport {
  sitting_date: string
  report_slug: string | null
}

function isSameReport(first: VoteOfReport, second: VoteOfReport): boolean {
  return (
    first.report_slug !== null &&
    first.report_slug === second.report_slug &&
    first.sitting_date === second.sitting_date
  )
}

export function groupVotesByReport<TVote extends VoteOfReport>(
  votes: TVote[]
): TVote[][] {
  const groups: TVote[][] = []
  for (const vote of votes) {
    const lastGroup: TVote[] | undefined = groups[groups.length - 1]
    if (lastGroup !== undefined && isSameReport(lastGroup[0], vote)) {
      lastGroup.push(vote)
    } else {
      groups.push([vote])
    }
  }
  return groups
}

// NOTE: a third reading on which every member voted as on the second takes one row with it. The API compares the names, so a pair with equal counts but different names keeps two rows.
export function groupDivisionsByReport<TDivision extends DivisionData>(
  divisions: TDivision[]
): DivisionReportGroup<TDivision>[] {
  const groups: DivisionReportGroup<TDivision>[] = []
  for (const [divisionIndex, division] of divisions.entries()) {
    const row = { division, label: division.label ?? UNNAMED_VOTE_LABEL }
    const lastGroup: DivisionReportGroup<TDivision> | undefined =
      groups[groups.length - 1]
    const isReportContinued =
      divisionIndex > 0 && isSameReport(divisions[divisionIndex - 1], division)
    if (!isReportContinued) {
      groups.push({ key: String(division.id), rows: [row] })
    } else if (division.is_same_votes_as_second_reading) {
      lastGroup.rows[lastGroup.rows.length - 1].label =
        SECOND_AND_THIRD_READING_LABEL
    } else {
      lastGroup.rows.push(row)
    }
  }
  return groups
}

// NOTE: a vote with both lists is shown by the names Hansard prints, as the report page shows it
export function getPanelDivision(
  division: GetDivisionResponse
): ReportDivisionData {
  const hansardVotes = division.votes.filter(
    (vote) => vote.list_source === DivisionVoteListSource.HANSARD
  )
  const isFromMinutes = hansardVotes.length === 0
  return {
    count_line_ordinal: division.speech_ordinal ?? 0,
    list_source: isFromMinutes
      ? DivisionVoteListSource.MINUTES
      : DivisionVoteListSource.HANSARD,
    minutes_sitting_date: isFromMinutes
      ? (division.minutes?.sitting_date ?? null)
      : null,
    minutes_file_url: isFromMinutes
      ? (division.minutes?.file_url ?? null)
      : null,
    question: division.question,
    votes: isFromMinutes ? division.votes : hansardVotes,
  }
}
