import { RowPanel } from '@/components/layout/RowPanel'
import { ListSeatsMembers } from '@/components/seats/ListSeatsMembers'
import { SwatchSeatsParty } from '@/components/seats/SwatchSeatsParty'
import { NUMBER_LOCALE } from '@/constants/constants'
import { ChamberBlockKind, type ChamberLegendRow } from '@/lib/chamberPlanSeats'

interface RowSeatsPartyProps {
  row: ChamberLegendRow
  openingDate: string
  parliamentNumber: number
  hasRuleAbove: boolean
}

export function RowSeatsParty({
  row,
  openingDate,
  parliamentNumber,
  hasRuleAbove,
}: RowSeatsPartyProps) {
  return (
    <RowPanel
      label={
        <span className="flex items-center gap-2">
          <SwatchSeatsParty
            block={row.block}
            aria-hidden="true"
            className="size-3"
          />
          {row.block.label}
        </span>
      }
      squares={null}
      countText={row.members.length.toLocaleString(NUMBER_LOCALE)}
      hasRuleAbove={hasRuleAbove}
      hasFullWidthNames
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
