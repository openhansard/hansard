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

// Radix keeps a hoverable tooltip open while the pointer heads toward it, and the slide-in covers the square, so a pointer sliding along a row was shown the last square's name. This one closes as the pointer leaves and lets the pointer through
export function TooltipSeatsMember({ block, name }: TooltipSeatsMemberProps) {
  return (
    <Tooltip disableHoverableContent>
      <TooltipTrigger asChild>
        <SwatchSeatsParty
          block={block}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent className="pointer-events-none">{name}</TooltipContent>
    </Tooltip>
  )
}
