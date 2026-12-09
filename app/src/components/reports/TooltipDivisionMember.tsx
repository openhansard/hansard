import { SwatchDivisionChoice } from '@/components/reports/SwatchDivisionChoice'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { DivisionVoteChoice } from '@/constants/divisions/enums'
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'

interface TooltipDivisionMemberProps {
  choice: DivisionVoteChoice
  name: string
}

export function TooltipDivisionMember({
  choice,
  name,
}: TooltipDivisionMemberProps) {
  const { isOpen, setIsOpen, triggerProps, contentProps } = useAdjacentTooltip()

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild {...triggerProps}>
        <SwatchDivisionChoice
          choice={choice}
          className="hover:ring-foreground hover:ring-offset-card hover:ring-2 hover:ring-offset-2"
        />
      </TooltipTrigger>
      <TooltipContent {...contentProps}>{name}</TooltipContent>
    </Tooltip>
  )
}
