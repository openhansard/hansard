import { SwatchSeatsParty } from '@/components/seats/SwatchSeatsParty'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { ChamberBlock } from '@/lib/chamberRows'

interface TooltipSeatsMemberProps {
  block: ChamberBlock
  name: string
}

export function TooltipSeatsMember({ block, name }: TooltipSeatsMemberProps) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <SwatchSeatsParty
          block={block}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent>{name}</TooltipContent>
    </Tooltip>
  )
}
