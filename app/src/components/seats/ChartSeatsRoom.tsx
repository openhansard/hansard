import { RowSeatsParty } from '@/components/seats/RowSeatsParty'
import { ChamberBlockKind } from '@/lib/chamberRows'
import type { SeatsRoom } from '@/lib/legislatureSeating'

interface ChartSeatsRoomProps {
  room: SeatsRoom
  openingDate: string
  parliamentNumber: number
}

export function ChartSeatsRoom({
  room,
  openingDate,
  parliamentNumber,
}: ChartSeatsRoomProps) {
  const firstNonPartyIndex = room.rows.findIndex(
    (row) =>
      row.block.kind === ChamberBlockKind.EX_OFFICIO ||
      row.block.kind === ChamberBlockKind.NOMINATED
  )
  return (
    <div className="@container min-w-0">
      <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
        <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
          {room.rows.map((row, index) => (
            <RowSeatsParty
              key={row.block.key}
              row={row}
              openingDate={openingDate}
              parliamentNumber={parliamentNumber}
              hasRuleAbove={index > 0 && index === firstNonPartyIndex}
            />
          ))}
        </div>
      </div>
    </div>
  )
}
