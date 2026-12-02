import type { ReportDivisionData } from '@/api/reports/getReport'
import { RowDivisionVotes } from '@/components/reports/RowDivisionVotes'
import { TextDivisionNames } from '@/components/reports/TextDivisionNames'
import { buildDivisionPanelRows } from '@/lib/divisionPanel'

interface ChartDivisionVotesProps {
  division: ReportDivisionData
  hasColumnMarkers: boolean
}

export function ChartDivisionVotes({
  division,
  hasColumnMarkers,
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
          <TextDivisionNames division={division} />
        </section>
      </div>
    </div>
  )
}
