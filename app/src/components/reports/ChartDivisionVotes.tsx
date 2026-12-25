import type { ReportDivisionData } from '@/api/reports/getReport'
import { TextDivisionQuestion } from '@/components/divisions/TextDivisionQuestion'
import { RowDivisionVotes } from '@/components/reports/RowDivisionVotes'
import { TextDivisionNames } from '@/components/reports/TextDivisionNames'
import {
  LINK_CLASS_NAME,
  RECORDED_VOTE_OFFICIAL_NOTE,
} from '@/constants/constants'
import { ALL_DIVISIONS_LINK_LABEL } from '@/constants/divisions/constants'
import { DivisionVoteListSource } from '@/constants/divisions/enums'
import type { ReportType } from '@/constants/reports/enums'
import { buildDivisionPanelRows } from '@/lib/divisionPanel'
import { isDivisionOnBill } from '@/lib/divisionQuestion'
import { Link } from '@tanstack/react-router'

interface ChartDivisionVotesProps {
  division: ReportDivisionData
  reportType: ReportType
  hasColumnMarkers: boolean
  hasDivisionsLink: boolean
}

export function ChartDivisionVotes({
  division,
  reportType,
  hasColumnMarkers,
  hasDivisionsLink,
}: ChartDivisionVotesProps) {
  const { partyRows, otherRows } = buildDivisionPanelRows(division.votes)

  return (
    <div className="mt-3 flex flex-col sm:flex-row sm:gap-2">
      {hasColumnMarkers && (
        <div className="hidden in-data-[columns=show]:block sm:w-16 sm:shrink-0" />
      )}
      <div className="@container max-w-[70ch] min-w-0 in-data-[width=wide]:max-w-none sm:flex-1">
        <section
          aria-label="Votes by party"
          className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4"
        >
          {division.question !== null &&
            !isDivisionOnBill(reportType, division.question.text) && (
              <TextDivisionQuestion
                question={division.question}
                className="mb-3"
              />
            )}
          <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
            {partyRows.map((row) => (
              <RowDivisionVotes key={row.key} row={row} hasRuleAbove={false} />
            ))}
            {otherRows.map((row, index) => (
              <RowDivisionVotes
                key={row.key}
                row={row}
                hasRuleAbove={index === 0}
              />
            ))}
          </div>
          {division.list_source === DivisionVoteListSource.MINUTES && (
            <TextDivisionNames division={division} />
          )}
          {hasDivisionsLink && (
            <p className="text-muted-foreground mt-3 text-sm leading-5">
              {RECORDED_VOTE_OFFICIAL_NOTE}
              <br />
              <Link to="/divisions" className={LINK_CLASS_NAME}>
                {ALL_DIVISIONS_LINK_LABEL}
              </Link>
            </p>
          )}
        </section>
      </div>
    </div>
  )
}
