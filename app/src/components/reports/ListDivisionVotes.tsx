import type { ReportDivisionData } from '@/api/reports/getReport'
import { TextDivisionQuestion } from '@/components/divisions/TextDivisionQuestion'
import { RowDivisionVotes } from '@/components/reports/RowDivisionVotes'
import { TextDivisionNames } from '@/components/reports/TextDivisionNames'
import { DivisionVoteListSource } from '@/constants/divisions/enums'
import type { ReportType } from '@/constants/reports/enums'
import { buildDivisionPanelRows } from '@/lib/divisionPanel'
import { isDivisionOnBill } from '@/lib/divisionQuestion'

interface ListDivisionVotesProps {
  division: ReportDivisionData
  reportType: ReportType | null
}

// The container around it sets @container, because the rows lay out by its width
export function ListDivisionVotes({
  division,
  reportType,
}: ListDivisionVotesProps) {
  const { partyRows, otherRows } = buildDivisionPanelRows(division.votes)

  return (
    <>
      {division.question !== null &&
        !isDivisionOnBill(reportType, division.question.text) && (
          <TextDivisionQuestion question={division.question} className="mb-3" />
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
        <TextDivisionNames
          minutesSittingDate={division.minutes_sitting_date}
          minutesFileUrl={division.minutes_file_url}
        />
      )}
    </>
  )
}
