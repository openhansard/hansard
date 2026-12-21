import { PopoverDefinition } from '@/components/layout/PopoverDefinition'
import { LAPSED_LABEL } from '@/constants/bills/constants'
import { LAPSED_DEFINITION } from '@/constants/constants'

// NOTE: the "+N Acts" trigger's type and dotted underline (TooltipOtherActs) with the note box of "backdated" (PopoverDefinition).
export function PopoverLapsed() {
  return (
    <PopoverDefinition definition={LAPSED_DEFINITION}>
      <span className="text-muted-foreground decoration-muted-foreground text-sm underline decoration-dotted underline-offset-2">
        {LAPSED_LABEL}
      </span>
    </PopoverDefinition>
  )
}
