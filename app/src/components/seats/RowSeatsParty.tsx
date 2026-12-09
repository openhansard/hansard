import { RowPanel } from '@/components/layout/RowPanel'
import { ListSeatsMembers } from '@/components/seats/ListSeatsMembers'
import { TooltipSeatsMember } from '@/components/seats/TooltipSeatsMember'
import { NUMBER_LOCALE } from '@/constants/constants'
import { ChamberBlockKind, type ChamberRow } from '@/lib/chamberRows'
import { splitIntoRuns } from '@/lib/divisionPanel'

interface RowSeatsPartyProps {
  row: ChamberRow
  openingDate: string
  parliamentNumber: number
  hasRuleAbove: boolean
}

function renderSquares(row: ChamberRow) {
  return splitIntoRuns(row.members).map((run, runIndex) => (
    <span key={runIndex} className="flex gap-0.5">
      {run.map((member, memberIndex) => (
        <TooltipSeatsMember
          key={memberIndex}
          block={row.block}
          name={member.name}
        />
      ))}
    </span>
  ))
}

export function RowSeatsParty({
  row,
  openingDate,
  parliamentNumber,
  hasRuleAbove,
}: RowSeatsPartyProps) {
  return (
    <RowPanel
      label={row.block.label}
      squares={renderSquares(row)}
      countText={row.members.length.toLocaleString(NUMBER_LOCALE)}
      hasRuleAbove={hasRuleAbove}
      hasFullWidthNames={false}
    >
      <ListSeatsMembers
        members={row.members}
        openingDate={openingDate}
        parliamentNumber={parliamentNumber}
        hasColumns={row.block.kind !== ChamberBlockKind.SPEAKER}
      />
    </RowPanel>
  )
}
