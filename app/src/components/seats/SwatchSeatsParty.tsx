import { PARTY_SQUARE_CLASS_NAMES } from '@/constants/seats/constants'
import { type ChamberBlock, ChamberBlockKind } from '@/lib/chamberPlanSeats'
import { cn } from '@/lib/utils'
import type { ComponentProps } from 'react'

const NO_PARTY_CLASS_NAME = 'bg-chamber-no-party'

interface SwatchSeatsPartyProps extends ComponentProps<'span'> {
  block: ChamberBlock
}

// The Speaker takes the gold lace of the Speaker's gown, so the chair reads as neither a party nor the Nominated Members
function getBlockClassName(block: ChamberBlock): string {
  if (block.kind === ChamberBlockKind.SPEAKER) return 'bg-chamber-speaker'
  if (block.kind !== ChamberBlockKind.PARTY) return NO_PARTY_CLASS_NAME
  return PARTY_SQUARE_CLASS_NAMES[block.key] ?? NO_PARTY_CLASS_NAME
}

// Every square is rimmed, so a white half reads on the card
export function SwatchSeatsParty({
  block,
  className,
  ...props
}: SwatchSeatsPartyProps) {
  return (
    <span
      className={cn(
        'border-foreground box-border block size-2 shrink-0 rounded-xs border',
        getBlockClassName(block),
        className
      )}
      {...props}
    />
  )
}
