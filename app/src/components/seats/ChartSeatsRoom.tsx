import { RowSeatsParty } from '@/components/seats/RowSeatsParty'
import { TooltipSeatsMember } from '@/components/seats/TooltipSeatsMember'
import type { ChamberBox } from '@/lib/chamberPlan'
import { ChamberBlockKind, SPEAKER_BLOCK } from '@/lib/chamberPlanSeats'
import type { SeatsRoom } from '@/lib/legislatureSeating'
import { cn } from '@/lib/utils'

interface ChartSeatsRoomProps {
  room: SeatsRoom
  openingDate: string
  parliamentNumber: number
}

function renderBox(box: ChamberBox, className: string, key?: number) {
  return (
    <span
      key={key}
      aria-hidden="true"
      className={cn('absolute', className)}
      style={{
        left: box.x,
        top: box.y,
        width: box.width,
        height: box.height,
      }}
    />
  )
}

function renderDrawing({ plan, seating }: SeatsRoom) {
  const places = [...seating.places].sort(
    (first, second) =>
      first.seat.y - second.seat.y || first.seat.x - second.seat.x
  )
  return (
    <div
      className="relative"
      style={{ width: plan.width, height: plan.height }}
    >
      {renderBox(
        plan.floor,
        plan.isOldChamber ? 'bg-chamber-floor-old' : 'bg-chamber-floor'
      )}
      {renderBox(plan.table, 'bg-chamber-table rounded-xs')}
      {plan.lecterns.map((box, index) =>
        renderBox(box, 'bg-chamber-timber', index)
      )}
      {plan.maceStands.map((box, index) =>
        renderBox(box, 'bg-chamber-timber', index)
      )}
      {plan.mace !== null &&
        renderBox(plan.mace, 'bg-chamber-mace rounded-[1px]')}
      {plan.rostrums.map((box, index) =>
        renderBox(box, 'bg-chamber-rostrum', index)
      )}
      {seating.speaker !== null && plan.speakerChair !== null && (
        <TooltipSeatsMember
          block={SPEAKER_BLOCK}
          name={seating.speaker.name}
          point={plan.speakerChair}
          squareSize={plan.squareSize}
        />
      )}
      {places.map((place) => (
        <TooltipSeatsMember
          key={`${place.seat.x},${place.seat.y}`}
          block={place.block}
          name={place.member.name}
          point={place.seat}
          squareSize={plan.squareSize}
        />
      ))}
    </div>
  )
}

export function ChartSeatsRoom({
  room,
  openingDate,
  parliamentNumber,
}: ChartSeatsRoomProps) {
  const rows = room.seating.legendRows
  const firstNonPartyIndex = rows.findIndex(
    (row) =>
      row.block.kind === ChamberBlockKind.EX_OFFICIO ||
      row.block.kind === ChamberBlockKind.NOMINATED
  )
  return (
    <div className="@container min-w-0">
      <div className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4">
        <div className="flex flex-col gap-4 @lg:flex-row @lg:items-start @lg:gap-10">
          <div className="@lg:shrink-0">{renderDrawing(room)}</div>
          <div className="grid min-w-0 flex-1 gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
            {rows.map((row, index) => (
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
    </div>
  )
}
