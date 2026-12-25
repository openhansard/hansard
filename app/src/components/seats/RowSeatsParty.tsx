import { RowPanel } from '@/components/layout/RowPanel'
import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { ListSeatsMembers } from '@/components/seats/ListSeatsMembers'
import { TooltipSeatsMember } from '@/components/seats/TooltipSeatsMember'
import { NUMBER_LOCALE } from '@/constants/constants'
import {
  EX_OFFICIO_MEMBERS_DEFINITION,
  NOMINATED_MEMBERS_JOINED_LABEL,
} from '@/constants/seats/constants'
import { ChamberBlockKind, type ChamberRow } from '@/lib/chamberRows'
import { splitIntoRuns } from '@/lib/divisionPanel'
import { formatSittingDate } from '@/lib/format'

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

// A row of Nominated Members who joined after the opening gives the day they joined under its label, as a report row's meta line sits under its title (ListPersonBills)
function renderLabel(row: ChamberRow) {
  if (row.block.kind === ChamberBlockKind.EX_OFFICIO) {
    return (
      <TooltipRowDefinition
        term={row.block.label}
        definition={EX_OFFICIO_MEMBERS_DEFINITION}
      />
    )
  }
  const joinedDate =
    row.members.find((member) => member.nominatedFrom !== null)
      ?.nominatedFrom ?? null
  if (joinedDate === null) return row.block.label
  return (
    <span className="flex flex-col gap-1">
      <span>{row.block.label}</span>
      <span className="text-muted-foreground">
        {NOMINATED_MEMBERS_JOINED_LABEL} {formatSittingDate(joinedDate)}
      </span>
    </span>
  )
}

export function RowSeatsParty({
  row,
  openingDate,
  parliamentNumber,
  hasRuleAbove,
}: RowSeatsPartyProps) {
  return (
    <RowPanel
      label={renderLabel(row)}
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
