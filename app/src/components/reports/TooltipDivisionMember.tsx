import { SwatchDivisionChoice } from '@/components/reports/SwatchDivisionChoice'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { DivisionVoteChoice } from '@/constants/divisions/enums'

interface TooltipDivisionMemberProps {
  choice: DivisionVoteChoice
  name: string
}

// Radix keeps a hoverable tooltip open while the pointer heads toward it, and the slide-in covers the square, so a pointer sliding along a row was shown the last square's name. This one closes as the pointer leaves and lets the pointer through
export function TooltipDivisionMember({
  choice,
  name,
}: TooltipDivisionMemberProps) {
  return (
    <Tooltip disableHoverableContent>
      <TooltipTrigger asChild>
        <SwatchDivisionChoice
          choice={choice}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent className="pointer-events-none">{name}</TooltipContent>
    </Tooltip>
  )
}
