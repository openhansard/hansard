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

export function TooltipDivisionMember({
  choice,
  name,
}: TooltipDivisionMemberProps) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <SwatchDivisionChoice
          choice={choice}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent>{name}</TooltipContent>
    </Tooltip>
  )
}
