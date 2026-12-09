import { SwatchSeatsParty } from '@/components/seats/SwatchSeatsParty'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'
import type { ChamberBlock } from '@/lib/chamberRows'

interface TooltipSeatsMemberProps {
  block: ChamberBlock
  name: string
}

export function TooltipSeatsMember({ block, name }: TooltipSeatsMemberProps) {
  const { isOpen, openOnPointerEnter, setIsOpen } = useAdjacentTooltip()

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild onPointerEnter={openOnPointerEnter}>
        <SwatchSeatsParty
          block={block}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent>{name}</TooltipContent>
    </Tooltip>
  )
}
