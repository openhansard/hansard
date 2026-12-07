import { SwatchSeatsParty } from '@/components/seats/SwatchSeatsParty'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { ChamberPoint } from '@/lib/chamberPlan'
import type { ChamberBlock } from '@/lib/chamberPlanSeats'

interface TooltipSeatsMemberProps {
  block: ChamberBlock
  name: string
  point: ChamberPoint
  squareSize: number
}

export function TooltipSeatsMember({
  block,
  name,
  point,
  squareSize,
}: TooltipSeatsMemberProps) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <SwatchSeatsParty
          block={block}
          className="hover:ring-foreground hover:ring-offset-card absolute hover:ring-2 hover:ring-offset-2"
          style={{
            left: point.x,
            top: point.y,
            width: squareSize,
            height: squareSize,
          }}
        />
      </TooltipTrigger>
      <TooltipContent>{name}</TooltipContent>
    </Tooltip>
  )
}
